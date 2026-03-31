"""Tests for screenshot OCR text categorization behavior."""

import pytest

from photos_organizer.ocr import categorize_screenshot_text


class TestChatGPTScreenshotsAreDetected:
    @pytest.mark.parametrize("text", [
        "3:40 ChatGPT 40 > and emotional resonance. It reflects my psyche",
        "7:32 111 5G: O, ChatGPT 40 > Exactly - and you already know that",
        "10:37 ChatGF X 10 1.0 This is what collapsed",  # garbled OCR
        "12:00 GPT-4 > Here is the analysis you requested",
    ])
    def test_chatgpt_patterns_match(self, text):
        cat, contact = categorize_screenshot_text(text)
        assert cat == "chatgpt"
        assert contact is None


class TestSocialMediaScreenshotsAreDetected:
    @pytest.mark.parametrize("text,expected", [
        ("Your story danielcap. Suggested for you Follow", "social"),
        ("5:58 Comments she and I were 14 reply", "social"),
        ("instagram.com/p/abc123", "social"),
        ("followers 1,473 posts 108", "social"),
        ("reddit.com/r/programming", "social"),
    ])
    def test_social_patterns_match(self, text, expected):
        cat, _ = categorize_screenshot_text(text)
        assert cat == expected


class TestWorkScreenshotsAreDetected:
    @pytest.mark.parametrize("text", [
        "5:10 risci 17 tools su each sy slack.com/archives/C0IMUS4E8BC",
        "Deploy CI/CD docker image updating",
        "NVB 6:00AM AWS has hard limits on my SSO",
    ])
    def test_work_patterns_match(self, text):
        cat, _ = categorize_screenshot_text(text)
        assert cat == "work"


class TestTextConversationsAreDetectedByUIPatterns:
    def test_imessage_marker(self):
        cat, _ = categorize_screenshot_text("11:47 Christa iMessage Today 10:37AM")
        assert cat == "text"

    def test_rcs_marker(self):
        cat, _ = categorize_screenshot_text("Some conversation text RCS")
        assert cat == "text"

    def test_carrier_time_pattern(self):
        cat, _ = categorize_screenshot_text("10:21 LTE Somebody talking here")
        assert cat == "text"

    def test_today_timestamp_pattern(self):
        cat, _ = categorize_screenshot_text("Today 11:21 AM Hope you have a good day")
        assert cat == "text"


class TestKnownContactsAreExtracted:
    def test_contact_name_detected(self):
        cat, contact = categorize_screenshot_text(
            "Hey what's up", contacts=["Alice", "Bob"]
        )
        # No match — neither Alice nor Bob in text
        assert cat == "other"

    def test_matching_contact_returned(self):
        cat, contact = categorize_screenshot_text(
            "Alice said she'd be there at 5",
            contacts=["Alice", "Bob"],
        )
        assert cat == "text"
        assert contact == "Alice"

    def test_first_matching_contact_wins(self):
        cat, contact = categorize_screenshot_text(
            "Alice told Bob to come over",
            contacts=["Alice", "Bob"],
        )
        assert contact == "Alice"


class TestFinancialScreenshotsAreDetected:
    @pytest.mark.parametrize("text", [
        "Venmo payment received $500",
        "Zelle transfer complete",
        "Check your bank account balance",
        "Wire deposit of $1500 confirmed",
    ])
    def test_financial_patterns_match(self, text):
        cat, _ = categorize_screenshot_text(text)
        assert cat == "financial"


class TestSecurityScreenshotsAreDetected:
    @pytest.mark.parametrize("text", [
        "Your backup codes: 5618 7883 2130",
        "Enter your password to continue",
        "myaccount.google.com/security",
        "2FA verification code: 483921",
    ])
    def test_security_patterns_match(self, text):
        cat, _ = categorize_screenshot_text(text)
        assert cat == "security"


class TestUnrecognizedTextFallsToOther:
    def test_random_text_is_other(self):
        cat, contact = categorize_screenshot_text("some random gibberish text here")
        assert cat == "other"
        assert contact is None

    def test_empty_text_is_other(self):
        cat, _ = categorize_screenshot_text("")
        assert cat == "other"


class TestCategoryPriorityOrder:
    def test_chatgpt_beats_text_conversation(self):
        """ChatGPT screenshots should not be classified as text conversations."""
        text = "10:21 LTE ChatGPT 40 > iMessage Delivered"
        cat, _ = categorize_screenshot_text(text)
        assert cat == "chatgpt"

    def test_social_beats_text_conversation(self):
        text = "10:21 LTE Instagram followers Suggested for you"
        cat, _ = categorize_screenshot_text(text)
        assert cat == "social"
