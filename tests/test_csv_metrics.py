"""Tests for the metrics written to CSV."""

from report_analysis.analyzer import AnalysisResult
from report_analysis.core.entities import EntitiesResult


def test_entities_are_exported(tmp_path):
    result = AnalysisResult(entities=EntitiesResult(entities={"PERSON": ["Ada", "Grace"]}))
    path = tmp_path / "out.csv"
    result.export(str(path))
    assert "Entities: PERSON" in path.read_text(encoding="utf-8")
