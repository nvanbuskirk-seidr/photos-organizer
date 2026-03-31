"""Read-only access to the macOS Photos SQLite database."""

import os
import sqlite3
from dataclasses import dataclass

# Apple Core Data epoch offset: seconds between Unix epoch (1970) and Core Data epoch (2001)
CORE_DATA_EPOCH_OFFSET = 978307200

DEFAULT_DB_PATH = os.path.expanduser(
    "~/Pictures/Photos Library.photoslibrary/database/Photos.sqlite"
)


@dataclass(frozen=True)
class MediaItem:
    """A single media item from the Photos library."""

    uuid: str
    kind: int  # 0=photo, 1=video
    is_screenshot: bool
    depth_type: int  # >0 = portrait mode
    is_favorite: bool
    date_created: float  # Core Data epoch
    camera_device: int  # 0=back, 1=front (selfie), -1=unknown
    imported_by: str  # e.g. "Camera", "Messages", "SpringBoard"
    original_filename: str
    stable_hash: bytes | None  # for duplicate detection


def connect(db_path: str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open the Photos database read-only."""
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Photos database not found: {db_path}")
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_all_media(conn: sqlite3.Connection) -> list[MediaItem]:
    """Fetch all non-trashed media items with metadata."""
    c = conn.cursor()
    c.execute("""
        SELECT
            a.ZUUID,
            a.ZKIND,
            a.ZISDETECTEDSCREENSHOT,
            a.ZDEPTHTYPE,
            a.ZFAVORITE,
            a.ZDATECREATED,
            COALESCE(b.ZCAMERACAPTUREDEVICE, -1) as ZCAMERACAPTUREDEVICE,
            COALESCE(b.ZIMPORTEDBYDISPLAYNAME, '') as ZIMPORTEDBYDISPLAYNAME,
            COALESCE(b.ZORIGINALFILENAME, '') as ZORIGINALFILENAME,
            b.ZORIGINALSTABLEHASH
        FROM ZASSET a
        LEFT JOIN ZADDITIONALASSETATTRIBUTES b ON a.Z_PK = b.ZASSET
        WHERE a.ZTRASHEDSTATE = 0
    """)
    return [
        MediaItem(
            uuid=row["ZUUID"],
            kind=row["ZKIND"],
            is_screenshot=row["ZISDETECTEDSCREENSHOT"] == 1,
            depth_type=row["ZDEPTHTYPE"] or 0,
            is_favorite=row["ZFAVORITE"] == 1,
            date_created=row["ZDATECREATED"] or 0,
            camera_device=row["ZCAMERACAPTUREDEVICE"],
            imported_by=row["ZIMPORTEDBYDISPLAYNAME"] or "",
            original_filename=row["ZORIGINALFILENAME"] or "",
            stable_hash=row["ZORIGINALSTABLEHASH"],
        )
        for row in c.fetchall()
    ]


def fetch_screenshots(conn: sqlite3.Connection) -> list[MediaItem]:
    """Fetch only screenshots."""
    return [m for m in fetch_all_media(conn) if m.is_screenshot]
