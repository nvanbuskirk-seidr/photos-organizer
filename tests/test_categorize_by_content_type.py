"""Tests for categorize_by_content_type behavior."""

from photos_organizer.categorize import categorize_by_content_type
from helpers import make_item


class TestVideosAreIdentifiedByKind:
    def test_kind_1_items_go_to_videos(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "video-001" in result.albums["Videos"]
        assert "video-002" in result.albums["Videos"]

    def test_kind_0_items_never_appear_in_videos(self, sample_library):
        result = categorize_by_content_type(sample_library)
        for uuid in result.albums["Videos"]:
            assert not uuid.startswith("camera")
            assert not uuid.startswith("screenshot")


class TestSelfiesAreDetectedByFrontCamera:
    def test_front_camera_goes_to_selfies(self):
        items = [make_item(uuid="s1", camera_device=1)]
        result = categorize_by_content_type(items)
        assert "s1" in result.albums["Selfies"]

    def test_front_camera_screenshot_is_not_a_selfie(self):
        items = [make_item(uuid="s1", camera_device=1, is_screenshot=True)]
        result = categorize_by_content_type(items)
        assert "Selfies" not in result.albums or "s1" not in result.albums.get("Selfies", [])
        assert "s1" in result.albums["Screenshots"]


class TestPortraitModeDetectedByDepthType:
    def test_depth_greater_than_zero_is_portrait(self):
        items = [make_item(uuid="p1", depth_type=2)]
        result = categorize_by_content_type(items)
        assert "p1" in result.albums["Portrait"]

    def test_portrait_selfie_goes_to_selfies_not_portrait(self):
        """Selfie priority is higher than portrait."""
        items = [make_item(uuid="ps1", depth_type=2, camera_device=1)]
        result = categorize_by_content_type(items)
        assert "ps1" in result.albums["Selfies"]
        assert "ps1" not in result.albums.get("Portrait", [])

    def test_portrait_screenshot_goes_to_screenshots(self):
        items = [make_item(uuid="pss1", depth_type=2, is_screenshot=True)]
        result = categorize_by_content_type(items)
        assert "pss1" in result.albums["Screenshots"]
        assert "pss1" not in result.albums.get("Portrait", [])


class TestScreenshotsAreDetectedByFlag:
    def test_screenshot_flag_routes_to_screenshots(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "screenshot-001" in result.albums["Screenshots"]

    def test_old_screenshots_also_appear_in_review(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "screenshot-003" in result.albums["Review - Old Screenshots"]
        assert "screenshot-003" in result.albums["Screenshots"]

    def test_recent_screenshots_not_in_review(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "screenshot-001" not in result.albums.get("Review - Old Screenshots", [])


class TestImportSourceRouting:
    def test_messages_source_goes_to_from_messages(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "messages-001" in result.albums["From Messages"]

    def test_chatgpt_source_goes_to_from_chatgpt(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "chatgpt-001" in result.albums["From ChatGPT"]

    def test_camera_source_goes_to_camera(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "camera-001" in result.albums["Camera"]

    def test_unknown_source_goes_to_other(self, sample_library):
        result = categorize_by_content_type(sample_library)
        assert "other-001" in result.albums["Other Saved"]
        assert "other-002" in result.albums["Other Saved"]


class TestDuplicatesFoundByHash:
    def test_items_with_same_hash_appear_in_review_duplicates(self, sample_library):
        result = categorize_by_content_type(sample_library)
        dupes = result.albums.get("Review - Duplicates", [])
        assert "dup-001" in dupes
        assert "dup-002" in dupes

    def test_unique_hashes_not_in_duplicates(self, sample_library):
        result = categorize_by_content_type(sample_library)
        dupes = result.albums.get("Review - Duplicates", [])
        assert "camera-001" not in dupes

    def test_duplicates_also_appear_in_primary_album(self, sample_library):
        """Duplicates album is non-exclusive: items should still be in their primary category."""
        result = categorize_by_content_type(sample_library)
        assert "dup-001" in result.albums["Camera"]
        assert "dup-001" in result.albums["Review - Duplicates"]


class TestPriorityOrderIsRespected:
    def test_video_beats_everything(self):
        """A video that is also a screenshot should be in Videos."""
        items = [make_item(uuid="v1", kind=1, is_screenshot=True)]
        result = categorize_by_content_type(items)
        assert "v1" in result.albums["Videos"]
        assert "v1" not in result.albums.get("Screenshots", [])

    def test_every_item_lands_in_exactly_one_primary_album(self, sample_library):
        result = categorize_by_content_type(sample_library)
        primary_albums = [
            "Videos", "Selfies", "Portrait", "Screenshots",
            "From Messages", "From ChatGPT", "Camera", "Other Saved",
        ]
        all_uuids = [item.uuid for item in sample_library]
        for uuid in all_uuids:
            placements = [
                name for name in primary_albums
                if uuid in result.albums.get(name, [])
            ]
            assert len(placements) == 1, f"{uuid} in {placements}"
