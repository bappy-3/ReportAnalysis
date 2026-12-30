"""Tests for CSV export safety."""

import csv

from report_analysis.analyzer import AnalysisResult
from report_analysis.core.summary import SummaryResult


def test_formula_is_neutralised(tmp_path):
    result = AnalysisResult(summary=SummaryResult(sentences=['=HYPERLINK("http://x")']))
    path = tmp_path / "out.csv"
    result.export(str(path))
    with path.open(newline="", encoding="utf-8") as f:
        rows = dict(list(csv.reader(f))[1:])
    assert rows["Summary"].startswith("'=")
