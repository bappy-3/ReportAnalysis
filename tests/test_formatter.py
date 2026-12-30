"""Tests for terminal output."""

from report_analysis.analyzer import AnalysisResult
from report_analysis.core.summary import SummaryResult


def test_brackets_in_summary_are_printed(capsys):
    result = AnalysisResult(summary=SummaryResult(sentences=["See [/appendix] and [1]."]))
    result.show()
    out = capsys.readouterr().out
    assert "[/appendix]" in out
    assert "[1]" in out
