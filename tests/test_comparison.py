"""Tests for report comparison."""

from report_analysis.core.comparison import compare_reports


def test_common_words_are_ranked_by_frequency():
    result = compare_reports("apple zebra zebra zebra", "apple zebra")
    assert result.common_words == ["zebra", "apple"]
