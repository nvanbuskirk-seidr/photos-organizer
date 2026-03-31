"""OCR screenshots using macOS Vision framework via Swift CLI."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

# Path to the bundled Swift OCR script
OCR_SCRIPT = Path(__file__).parent.parent.parent / "scripts" / "ocr_batch.swift"


def ocr_directory(directory: str | Path, script_path: str | Path | None = None) -> dict[str, str]:
    """
    Run Vision OCR on all images in a directory.

    Returns: dict of basename (no extension) → detected text.
    """
    script = str(script_path or OCR_SCRIPT)
    result = subprocess.run(
        ["swift", script, str(directory)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    results: dict[str, str] = {}
    for line in result.stdout.strip().split("\n"):
        if "\t" in line:
            basename, text = line.split("\t", 1)
            if text not in ("ERROR_LOADING", "OCR_ERROR", "NO_TEXT"):
                results[basename] = text
    return results


def build_basename_map(items: list[dict]) -> dict[str, str]:
    """
    Build basename (no extension) → UUID map from screenshot records.

    Photos.app converts PNG→JPEG on export, so we MUST match
    without file extension. Handles duplicate filenames by appending (1), (2), etc.
    """
    name_counts: dict[str, int] = {}
    base_to_uuid: dict[str, str] = {}

    for item in items:
        origname = item.get("origname") or item.get("original_filename", "")
        uuid = item.get("uuid", "")
        if not origname or not uuid:
            continue

        base = os.path.splitext(origname)[0]

        if base not in name_counts:
            name_counts[base] = 0
            base_to_uuid[base] = uuid
            base_to_uuid[base.lower()] = uuid
        else:
            name_counts[base] += 1
            renamed = f"{base} ({name_counts[base]})"
            base_to_uuid[renamed] = uuid
            base_to_uuid[renamed.lower()] = uuid

    return base_to_uuid


# --- Screenshot text categorization ---

DEFAULT_CONTACTS: list[str] = []
"""Override with actual contact names for text conversation detection."""


def categorize_screenshot_text(
    text: str,
    contacts: list[str] | None = None,
) -> tuple[str, str | None]:
    """
    Categorize a screenshot by its OCR text content.

    Returns: (category, contact_name_or_None)

    Categories:
        chatgpt, social, work, email, security, settings, text, financial, other
    """
    known = contacts or DEFAULT_CONTACTS

    if re.search(r"ChatGPT|GPT[-\s]?4|ChatGF", text, re.I):
        return ("chatgpt", None)

    if re.search(
        r"Instagram|instagram\.com|Snapchat|TikTok|tiktok\.com|"
        r"Reddit|reddit\.com|Substack|Threads|followers|"
        r"Suggested for you|Follow\b.*\bpost|"
        r"Comments?\s.*\b(reply|Reply)",
        text, re.I,
    ):
        return ("social", None)

    if re.search(
        r"Slack|slack\.com|JIRA|Confluence|"
        r"AWS\b|SSO\b|deploy|CI/CD|docker|kubernetes",
        text, re.I,
    ):
        return ("work", None)

    if re.search(r"Gmail|mail\.google\.com|Inbox.*Promo", text, re.I):
        return ("email", None)

    if re.search(
        r"backup codes|password|authenticat|myaccount\.google|iVerify|2FA",
        text, re.I,
    ):
        return ("security", None)

    if re.search(r"Battery\s+(Health|Level)|Settings.*(Wi-Fi|Display|General)", text, re.I):
        return ("settings", None)

    # Text conversation detection
    is_convo = False
    contact = None

    if re.search(r"iMessage|Text Message|\bRCS\b|Delivered$", text, re.I):
        is_convo = True
    elif re.search(r"^\d{1,2}:\d{2}\s+.{0,20}(LTE|5G|III|11)", text):
        is_convo = True
    elif re.search(r"^(Today|Yesterday)\s+\d{1,2}:\d{2}", text):
        is_convo = True

    for name in known:
        if name in text:
            contact = name
            is_convo = True
            break

    if not is_convo and re.search(
        r"(I love you|I'm sorry|baby\b|babe\b|forgive|trust\b.*\bheal)",
        text, re.I,
    ):
        is_convo = True

    if is_convo:
        return ("text", contact)

    if re.search(
        r"Venmo|PayPal|bank\s+account|Zelle|transaction|deposit|\$\d{3,}",
        text, re.I,
    ):
        return ("financial", None)

    return ("other", None)
