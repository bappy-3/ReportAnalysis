"""Tests for result export."""

from report_analysis.analyzer import AnalysisResult
from report_analysis.core.summary import SummaryResult


def test_html_export_escapes_report_text(tmp_path):
    result = AnalysisResult(
        text="<script>alert(1)</script>",
        summary=SummaryResult(sentences=["<script>alert(1)</script>"]),
    )
    output = tmp_path / "report.html"
    result.export(str(output))
    content = output.read_text(encoding="utf-8")
    assert "<script>" not in content
    assert "&lt;script&gt;" in content
