"""Tests for language detection."""

from report_analysis.core.language import LanguageResult, detect_language


def test_same_text_gives_same_result():
    text = "The quarterly report was published today."
    assert detect_language(text) == detect_language(text)


def test_zero_confidence_is_kept():
    assert LanguageResult("en", "English", 0.0).to_dict()["confidence"] == 0.0
