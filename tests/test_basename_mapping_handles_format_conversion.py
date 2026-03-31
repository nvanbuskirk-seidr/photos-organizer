"""Tests for basename mapping — the critical fix for Photos PNG→JPEG conversion."""

from photos_organizer.ocr import build_basename_map


class TestBasenameMapStripsExtensions:
    def test_png_and_jpeg_map_to_same_basename(self):
        """Photos converts PNG→JPEG on export. Basenames must match regardless."""
        items = [
            {"uuid": "AAA-111", "origname": "IMG_0823.PNG"},
        ]
        mapping = build_basename_map(items)
        assert mapping["IMG_0823"] == "AAA-111"

    def test_heic_extension_is_stripped(self):
        items = [{"uuid": "BBB-222", "origname": "IMG_1234.HEIC"}]
        mapping = build_basename_map(items)
        assert mapping["IMG_1234"] == "BBB-222"

    def test_case_insensitive_lookup(self):
        items = [{"uuid": "CCC-333", "origname": "IMG_0001.PNG"}]
        mapping = build_basename_map(items)
        assert mapping["img_0001"] == "CCC-333"


class TestDuplicateFilenamesGetNumbered:
    def test_second_duplicate_gets_parenthesized_number(self):
        items = [
            {"uuid": "DUP-001", "origname": "IMG_0151.PNG"},
            {"uuid": "DUP-002", "origname": "IMG_0151.PNG"},
        ]
        mapping = build_basename_map(items)
        assert mapping["IMG_0151"] == "DUP-001"
        assert mapping["IMG_0151 (1)"] == "DUP-002"

    def test_three_duplicates(self):
        items = [
            {"uuid": "A", "origname": "IMG_2219.PNG"},
            {"uuid": "B", "origname": "IMG_2219.PNG"},
            {"uuid": "C", "origname": "IMG_2219.PNG"},
        ]
        mapping = build_basename_map(items)
        assert mapping["IMG_2219"] == "A"
        assert mapping["IMG_2219 (1)"] == "B"
        assert mapping["IMG_2219 (2)"] == "C"


class TestEmptyOrMissingFilenamesAreSkipped:
    def test_empty_origname_skipped(self):
        items = [
            {"uuid": "GOOD", "origname": "IMG_0001.PNG"},
            {"uuid": "BAD", "origname": ""},
        ]
        mapping = build_basename_map(items)
        assert "IMG_0001" in mapping
        assert len(mapping) == 2  # IMG_0001 + img_0001

    def test_none_origname_skipped(self):
        items = [
            {"uuid": "GOOD", "origname": "IMG_0001.PNG"},
            {"uuid": "BAD", "origname": None},
        ]
        mapping = build_basename_map(items)
        assert len(mapping) == 2

    def test_missing_uuid_skipped(self):
        items = [{"uuid": "", "origname": "IMG_0001.PNG"}]
        mapping = build_basename_map(items)
        assert len(mapping) == 0
