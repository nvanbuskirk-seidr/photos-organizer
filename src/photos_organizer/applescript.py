"""AppleScript bridge for Photos.app mutations (create albums, add items)."""

from __future__ import annotations

import subprocess

BATCH_SIZE = 50


def uuid_to_applescript_id(uuid: str) -> str:
    """Convert a Photos SQLite UUID to an AppleScript media item ID."""
    return f"{uuid}/L0/001"


def ensure_photos_running() -> None:
    """Activate Photos.app (launch if not running)."""
    subprocess.run(
        ["osascript", "-e", 'tell application "Photos" to activate'],
        capture_output=True,
        timeout=10,
    )


def create_album(name: str) -> bool:
    """
    Create an album in Photos.app if it doesn't exist.

    Returns True if created, False if it already existed.
    """
    script = f'''
    tell application "Photos"
        if not (exists album "{name}") then
            make new album named "{name}"
            return "created"
        else
            return "exists"
        end if
    end tell
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Failed to create album '{name}': {result.stderr.strip()}")
    return result.stdout.strip() == "created"


def delete_album(name: str) -> bool:
    """Delete an album. Returns True if deleted, False if not found."""
    script = f'''
    tell application "Photos"
        if exists album "{name}" then
            delete album "{name}"
            return "deleted"
        else
            return "not_found"
        end if
    end tell
    '''
    result = subprocess.run(
        ["osascript", "-e", script],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result.stdout.strip() == "deleted"


def add_items_to_album(
    album_name: str,
    uuids: list[str],
    batch_size: int = BATCH_SIZE,
    on_progress: callable | None = None,
) -> int:
    """
    Add media items to an album in batches.

    Returns the number of items successfully added.
    """
    total = len(uuids)
    added = 0

    for i in range(0, total, batch_size):
        batch = uuids[i : i + batch_size]
        item_refs = ", ".join(
            f'media item id "{uuid_to_applescript_id(u)}"' for u in batch
        )
        script = f'''
        tell application "Photos"
            set theAlbum to album "{album_name}"
            set theItems to {{{item_refs}}}
            add theItems to theAlbum
        end tell
        '''
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=120,
        )
        added += len(batch)
        if on_progress:
            on_progress(added, total)

    return added


def get_album_count() -> int:
    """Return the number of albums in Photos."""
    result = subprocess.run(
        ["osascript", "-e", "tell application \"Photos\" to return count of albums"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return int(result.stdout.strip())


def get_media_count() -> int:
    """Return the total number of media items in Photos."""
    result = subprocess.run(
        ["osascript", "-e", "tell application \"Photos\" to return count of media items"],
        capture_output=True,
        text=True,
        timeout=10,
    )
    return int(result.stdout.strip())


def export_items(uuids: list[str], dest: str, batch_size: int = BATCH_SIZE) -> None:
    """Export media items to a directory."""
    for i in range(0, len(uuids), batch_size):
        batch = uuids[i : i + batch_size]
        item_refs = ", ".join(
            f'media item id "{uuid_to_applescript_id(u)}"' for u in batch
        )
        script = f'''
        tell application "Photos"
            set theItems to {{{item_refs}}}
            set exportPath to POSIX file "{dest}"
            export theItems to exportPath
        end tell
        '''
        subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=180,
        )
