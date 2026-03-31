"""Tests for database reading behavior."""

from photos_organizer.db import fetch_all_media
from helpers import populate_db


class TestFetchAllMediaReadsFromPhotosSchema:
    def test_returns_empty_for_empty_db(self, in_memory_db):
        items = fetch_all_media(in_memory_db)
        assert items == []

    def test_reads_basic_photo(self, in_memory_db):
        populate_db(in_memory_db, [
            {"uuid": "AAA-111", "kind": 0, "imported_by": "Camera"},
        ])
        items = fetch_all_media(in_memory_db)
        assert len(items) == 1
        assert items[0].uuid == "AAA-111"
        assert items[0].kind == 0

    def test_reads_video(self, in_memory_db):
        populate_db(in_memory_db, [{"uuid": "VID-001", "kind": 1}])
        items = fetch_all_media(in_memory_db)
        assert items[0].kind == 1

    def test_reads_screenshot_flag(self, in_memory_db):
        populate_db(in_memory_db, [{"uuid": "SS-001", "is_screenshot": 1}])
        items = fetch_all_media(in_memory_db)
        assert items[0].is_screenshot is True

    def test_reads_selfie_camera_device(self, in_memory_db):
        populate_db(in_memory_db, [{"uuid": "SF-001", "camera_device": 1}])
        items = fetch_all_media(in_memory_db)
        assert items[0].camera_device == 1

    def test_reads_portrait_depth(self, in_memory_db):
        populate_db(in_memory_db, [{"uuid": "PT-001", "depth_type": 2}])
        items = fetch_all_media(in_memory_db)
        assert items[0].depth_type == 2


class TestTrashedItemsAreExcluded:
    def test_trashed_items_not_returned(self, in_memory_db):
        populate_db(in_memory_db, [
            {"uuid": "ACTIVE-001", "trashed": 0},
            {"uuid": "TRASHED-001", "trashed": 1},
        ])
        items = fetch_all_media(in_memory_db)
        uuids = [i.uuid for i in items]
        assert "ACTIVE-001" in uuids
        assert "TRASHED-001" not in uuids


class TestImportSourceIsPreserved:
    def test_import_source_read_from_attributes(self, in_memory_db):
        populate_db(in_memory_db, [
            {"uuid": "MSG-001", "imported_by": "Messages"},
            {"uuid": "CAM-001", "imported_by": "Camera"},
            {"uuid": "GPT-001", "imported_by": "ChatGPT"},
        ])
        items = fetch_all_media(in_memory_db)
        sources = {i.uuid: i.imported_by for i in items}
        assert sources["MSG-001"] == "Messages"
        assert sources["CAM-001"] == "Camera"
        assert sources["GPT-001"] == "ChatGPT"
