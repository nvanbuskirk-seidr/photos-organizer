"""Tests for duplicate detection behavior."""

from photos_organizer.categorize import find_duplicates
from helpers import make_item


class TestFindDuplicatesByStableHash:
    def test_no_duplicates_returns_empty(self):
        items = [
            make_item(uuid="a", stable_hash=b"hash1"),
            make_item(uuid="b", stable_hash=b"hash2"),
        ]
        assert find_duplicates(items) == []

    def test_two_items_same_hash_are_duplicates(self):
        items = [
            make_item(uuid="a", stable_hash=b"SAME"),
            make_item(uuid="b", stable_hash=b"SAME"),
        ]
        groups = find_duplicates(items)
        assert len(groups) == 1
        assert set(groups[0]) == {"a", "b"}

    def test_multiple_duplicate_groups(self):
        items = [
            make_item(uuid="a1", stable_hash=b"GROUP_A"),
            make_item(uuid="a2", stable_hash=b"GROUP_A"),
            make_item(uuid="b1", stable_hash=b"GROUP_B"),
            make_item(uuid="b2", stable_hash=b"GROUP_B"),
            make_item(uuid="b3", stable_hash=b"GROUP_B"),
            make_item(uuid="unique", stable_hash=b"UNIQUE"),
        ]
        groups = find_duplicates(items)
        assert len(groups) == 2

    def test_none_hash_items_are_not_grouped(self):
        items = [
            make_item(uuid="a", stable_hash=None),
            make_item(uuid="b", stable_hash=None),
        ]
        assert find_duplicates(items) == []
