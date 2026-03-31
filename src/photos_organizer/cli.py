"""Command-line interface for photos-organizer."""

import argparse
import sys
import time

from . import __version__
from .applescript import add_items_to_album, create_album, ensure_photos_running
from .categorize import categorize_by_content_type
from .db import DEFAULT_DB_PATH, connect, fetch_all_media


def progress_printer(added: int, total: int) -> None:
    pct = added / total * 100
    print(f"  [{added}/{total}] ({pct:.0f}%)", end="\r", flush=True)


def cmd_organize(args: argparse.Namespace) -> None:
    """Organize photos into albums by content type."""
    print(f"photos-organizer v{__version__}")
    print("=" * 50)

    ensure_photos_running()
    time.sleep(1)

    print(f"\nQuerying {args.db}...")
    conn = connect(args.db)
    items = fetch_all_media(conn)
    conn.close()
    print(f"  {len(items)} media items")

    result = categorize_by_content_type(items, old_screenshot_cutoff_days=args.days)

    print("\nCategory breakdown:")
    for name, uuids in sorted(result.albums.items(), key=lambda x: -len(x[1])):
        print(f"  {name:30s} {len(uuids):5d}")

    if args.dry_run:
        print("\n[DRY RUN] No albums created.")
        return

    print(f"\nCreating {len(result.albums)} albums...\n")
    for album_name, uuids in sorted(result.albums.items(), key=lambda x: -len(x[1])):
        if not uuids:
            continue
        print(f"  {album_name} ({len(uuids)} items)")
        create_album(album_name)
        add_items_to_album(album_name, uuids, on_progress=progress_printer)
        print()

    print("Done!")


def cmd_stats(args: argparse.Namespace) -> None:
    """Show library statistics."""
    conn = connect(args.db)
    items = fetch_all_media(conn)
    conn.close()

    videos = sum(1 for i in items if i.kind == 1)
    screenshots = sum(1 for i in items if i.is_screenshot)
    selfies = sum(1 for i in items if i.camera_device == 1)
    portraits = sum(1 for i in items if i.depth_type > 0)
    favorites = sum(1 for i in items if i.is_favorite)

    sources: dict[str, int] = {}
    for i in items:
        sources[i.imported_by or "(unknown)"] = sources.get(i.imported_by or "(unknown)", 0) + 1

    print(f"Total items:  {len(items)}")
    print(f"Photos:       {len(items) - videos}")
    print(f"Videos:       {videos}")
    print(f"Screenshots:  {screenshots}")
    print(f"Selfies:      {selfies}")
    print(f"Portrait:     {portraits}")
    print(f"Favorites:    {favorites}")
    print(f"\nBy source:")
    for src, count in sorted(sources.items(), key=lambda x: -x[1]):
        print(f"  {src:20s} {count:5d}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="photos-organizer",
        description="Organize your macOS Photos library by content type.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--db", default=DEFAULT_DB_PATH, help="Path to Photos.sqlite database"
    )

    sub = parser.add_subparsers(dest="command")

    org = sub.add_parser("organize", help="Organize photos into albums")
    org.add_argument("--dry-run", action="store_true", help="Show categories without creating albums")
    org.add_argument("--days", type=int, default=365, help="Old screenshot cutoff in days (default: 365)")

    sub.add_parser("stats", help="Show library statistics")

    args = parser.parse_args(argv)
    if args.command == "organize":
        cmd_organize(args)
    elif args.command == "stats":
        cmd_stats(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
