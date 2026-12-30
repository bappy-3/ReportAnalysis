"""Tests for mistyped file paths."""

import pytest

from report_analysis import ReportAnalyzer


@pytest.mark.parametrize("path", ["missing.pdf", "reports/q1 final.docx"])
def test_missing_file_raises(path):
    with pytest.raises(FileNotFoundError):
        ReportAnalyzer(path).text


def test_sentence_mentioning_a_file_is_still_text():
    text = "The figures are in summary.pdf"
    assert ReportAnalyzer(text).text == text
