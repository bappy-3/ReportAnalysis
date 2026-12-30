"""Tests for word counting beyond plain ASCII."""

from report_analysis.core.stats import compute_stats


def test_accented_words_and_contractions():
    result = compute_stats("The caf\u00e9 don't close. Na\u00efve plans fail.")
    assert result.word_count == 7
