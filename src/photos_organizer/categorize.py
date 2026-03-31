"""Categorize media items by content type, source, and metadata."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from .db import CORE_DATA_EPOCH_OFFSET, MediaItem


@dataclass
class CategoryResult:
    """Result of categorizing a media library."""

    albums: dict[str, list[str]] = field(default_factory=dict)
    """Album name → list of UUIDs."""

    def add(self, album: str, uuid: str) -> None:
        self.albums.setdefault(album, []).append(uuid)

    def counts(self) -> dict[str, int]:
        return {name: len(uuids) for name, uuids in self.albums.items()}


def categorize_by_content_type(
    items: list[MediaItem],
    old_screenshot_cutoff_days: int = 365,
) -> CategoryResult:
    """
    Categorize media items into albums by content type.

    Priority order (first match wins):
    1. Videos
    2. Selfies (front camera, not screenshot)
    3. Portrait (depth > 0, not selfie/screenshot)
    4. Screenshots
    5. From Messages
    6. From ChatGPT
    7. Camera
    8. Other Saved

    Also creates review albums (non-exclusive):
    - Review - Duplicates
    - Review - Old Screenshots
    """
    result = CategoryResult()
    hash_groups: dict[bytes, list[str]] = {}

    cutoff = time.time() - (old_screenshot_cutoff_days * 86400) - CORE_DATA_EPOCH_OFFSET

    for item in items:
        # Track hashes for duplicate detection
        if item.stable_hash is not None:
            hash_groups.setdefault(item.stable_hash, []).append(item.uuid)

        # Priority-based categorization
        if item.kind == 1:
            result.add("Videos", item.uuid)
        elif item.camera_device == 1 and not item.is_screenshot:
            result.add("Selfies", item.uuid)
        elif item.depth_type > 0 and item.camera_device != 1 and not item.is_screenshot:
            result.add("Portrait", item.uuid)
        elif item.is_screenshot:
            result.add("Screenshots", item.uuid)
            if item.date_created < cutoff:
                result.add("Review - Old Screenshots", item.uuid)
        elif item.imported_by == "Messages":
            result.add("From Messages", item.uuid)
        elif item.imported_by == "ChatGPT":
            result.add("From ChatGPT", item.uuid)
        elif item.imported_by == "Camera":
            result.add("Camera", item.uuid)
        else:
            result.add("Other Saved", item.uuid)

    # Non-exclusive: duplicates
    for hash_val, uuids in hash_groups.items():
        if len(uuids) > 1:
            for uuid in uuids:
                result.add("Review - Duplicates", uuid)

    return result


def find_duplicates(items: list[MediaItem]) -> list[list[str]]:
    """Find groups of duplicate items by stable hash. Returns list of UUID groups."""
    hash_groups: dict[bytes, list[str]] = {}
    for item in items:
        if item.stable_hash is not None:
            hash_groups.setdefault(item.stable_hash, []).append(item.uuid)
    return [uuids for uuids in hash_groups.values() if len(uuids) > 1]
