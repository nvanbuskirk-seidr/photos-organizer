"""Test helpers and factories."""

from photos_organizer.db import MediaItem


_counter = 0


def make_item(**overrides) -> MediaItem:
    """Factory for MediaItem with sensible defaults. Each call gets a unique hash."""
    global _counter
    _counter += 1
    defaults = dict(
        uuid="TEST-UUID-0001",
        kind=0,
        is_screenshot=False,
        depth_type=0,
        is_favorite=False,
        date_created=800000000.0,
        camera_device=0,
        imported_by="Camera",
        original_filename="IMG_0001.HEIC",
        stable_hash=f"hash{_counter:06d}".encode(),
    )
    defaults.update(overrides)
    return MediaItem(**defaults)


def populate_db(conn, items: list[dict]) -> None:
    """Insert test items into the in-memory DB."""
    for i, item in enumerate(items, 1):
        conn.execute(
            """INSERT INTO ZASSET
            (Z_PK, ZUUID, ZKIND, ZISDETECTEDSCREENSHOT, ZDEPTHTYPE,
             ZFAVORITE, ZDATECREATED, ZTRASHEDSTATE)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                i,
                item.get("uuid", f"UUID-{i}"),
                item.get("kind", 0),
                item.get("is_screenshot", 0),
                item.get("depth_type", 0),
                item.get("favorite", 0),
                item.get("date_created", 800000000.0),
                item.get("trashed", 0),
            ),
        )
        conn.execute(
            """INSERT INTO ZADDITIONALASSETATTRIBUTES
            (Z_PK, ZASSET, ZCAMERACAPTUREDEVICE, ZIMPORTEDBYDISPLAYNAME,
             ZORIGINALFILENAME, ZORIGINALSTABLEHASH)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (
                i,
                i,
                item.get("camera_device", -1),
                item.get("imported_by", ""),
                item.get("original_filename", f"IMG_{i:04d}.HEIC"),
                item.get("stable_hash"),
            ),
        )
    conn.commit()
