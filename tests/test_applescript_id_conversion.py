"""Tests for the UUID → AppleScript ID bridge."""

from photos_organizer.applescript import uuid_to_applescript_id


class TestUuidToApplescriptIdAppendsPath:
    def test_standard_uuid_gets_path_suffix(self):
        result = uuid_to_applescript_id("7B26C234-490A-47F5-99BE-9616E70D05DC")
        assert result == "7B26C234-490A-47F5-99BE-9616E70D05DC/L0/001"

    def test_another_uuid(self):
        result = uuid_to_applescript_id("E5F6BB77-3686-46A8-B987-9D9EC324F41C")
        assert result == "E5F6BB77-3686-46A8-B987-9D9EC324F41C/L0/001"

    def test_empty_uuid_still_appends(self):
        """Edge case: empty string still gets suffix."""
        result = uuid_to_applescript_id("")
        assert result == "/L0/001"
