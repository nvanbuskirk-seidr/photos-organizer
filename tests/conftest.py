"""Shared fixtures for tests."""

import sqlite3

import pytest

from helpers import make_item


@pytest.fixture
def sample_library():
    """A small synthetic photo library covering all content types."""
    return [
        make_item(uuid="video-001", kind=1, imported_by="Camera"),
        make_item(uuid="video-002", kind=1, imported_by="Camera"),
        make_item(uuid="selfie-001", camera_device=1, imported_by="Camera"),
        make_item(uuid="portrait-001", depth_type=2, imported_by="Camera"),
        make_item(uuid="portrait-002", depth_type=1, imported_by="Camera"),
        make_item(uuid="screenshot-001", is_screenshot=True, imported_by="SpringBoard"),
        make_item(uuid="screenshot-002", is_screenshot=True, imported_by="SpringBoard"),
        make_item(uuid="screenshot-003", is_screenshot=True, imported_by="SpringBoard",
                  date_created=100000.0),
        make_item(uuid="messages-001", imported_by="Messages"),
        make_item(uuid="chatgpt-001", imported_by="ChatGPT"),
        make_item(uuid="camera-001", imported_by="Camera"),
        make_item(uuid="camera-002", imported_by="Camera"),
        make_item(uuid="other-001", imported_by="Safari"),
        make_item(uuid="other-002", imported_by=""),
        make_item(uuid="dup-001", stable_hash=b"SAME_HASH", imported_by="Camera"),
        make_item(uuid="dup-002", stable_hash=b"SAME_HASH", imported_by="Camera"),
    ]


@pytest.fixture
def in_memory_db():
    """Create an in-memory SQLite DB with the Photos schema for testing."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE ZASSET (
            Z_PK INTEGER PRIMARY KEY,
            ZUUID VARCHAR,
            ZKIND INTEGER DEFAULT 0,
            ZISDETECTEDSCREENSHOT INTEGER DEFAULT 0,
            ZDEPTHTYPE INTEGER DEFAULT 0,
            ZFAVORITE INTEGER DEFAULT 0,
            ZDATECREATED TIMESTAMP DEFAULT 0,
            ZTRASHEDSTATE INTEGER DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE TABLE ZADDITIONALASSETATTRIBUTES (
            Z_PK INTEGER PRIMARY KEY,
            ZASSET INTEGER,
            ZCAMERACAPTUREDEVICE INTEGER DEFAULT -1,
            ZIMPORTEDBYDISPLAYNAME VARCHAR DEFAULT '',
            ZORIGINALFILENAME VARCHAR DEFAULT '',
            ZORIGINALSTABLEHASH BLOB
        )
    """)
    return conn
