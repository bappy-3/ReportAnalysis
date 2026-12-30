"""Tests for the high-level ReportAnalyzer API."""
import pytest
from report_analysis import ReportAnalyzer

TEXT = (
    "The quarterly financial report showed unprecedented revenue growth. "
    "Revenue increased by thirty percent due to expansion into new markets. "
    "Customer acquisition was driven by targeted marketing campaigns and "
    "innovative product launches. The team worked exceptionally hard this quarter."
)


def test_basic_analyze():
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze()
    assert result.text == TEXT
    assert result.sentiment is not None
    assert result.stats is not None
    assert result.readability is not None
    assert result.keywords is not None
    assert result.summary is not None


def test_selective_modules():
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["sentiment", "stats"])
    assert result.sentiment is not None
    assert result.stats is not None
    assert result.readability is None
    assert result.keywords is None


def test_sentiment_label():
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["sentiment"])
    assert result.sentiment.label in ("positive", "negative", "neutral")


def test_summary_sentences():
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["summary"], summary_sentences=2)
    assert len(result.summary.sentences) <= 2


def test_legacy_doc_is_rejected(tmp_path):
    path = tmp_path / "report.doc"
    path.write_bytes(b"not a docx file")
    with pytest.raises(ValueError, match="docx"):
        ReportAnalyzer(str(path)).analyze()


def test_compare_with():
    ra1 = ReportAnalyzer("Revenue grew by 30% this quarter.")
    ra2 = ReportAnalyzer("Revenue increased significantly in Q2.")
    comparison = ra1.compare_with(ra2)
    assert 0.0 <= comparison.similarity_score <= 1.0
    assert isinstance(comparison.similarity_label, str)


def test_to_dict():
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["sentiment", "stats"])
    d = result.to_dict()
    assert "sentiment" in d
    assert "stats" in d


def test_export_json(tmp_path):
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["sentiment", "stats"])
    output = str(tmp_path / "test.json")
    saved = result.export(output)
    import os
    assert os.path.isfile(saved)


def test_export_html(tmp_path):
    ra = ReportAnalyzer(TEXT)
    result = ra.analyze(include=["sentiment", "readability"])
    output = str(tmp_path / "test.html")
    saved = result.export(output)
    import os
    assert os.path.isfile(saved)
    content = open(saved).read()
    assert "Report Analysis" in content
