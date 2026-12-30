"""Language limitations remain visible beside requested analysis results."""

import csv
import json
from unittest.mock import Mock

import pytest

import report_analysis.analyzer as analyzer
from report_analysis.analyzer import AnalysisResult, ReportAnalyzer
from report_analysis.core.language import LanguageResult
from report_analysis.output.formatter import _print_plain


TEXT = "Synthetic report text with enough words for language detection."


@pytest.mark.parametrize("module,function", [
    ("sentiment", "analyze_sentiment"), ("readability", "analyze_readability"),
    ("keywords", "extract_keywords"), ("summary", "summarize"), ("entities", "extract_entities"),
])
def test_non_english_warning_keeps_requested_results(module, function, monkeypatch):
    detect = Mock(return_value=LanguageResult("fr", "French", .99))
    monkeypatch.setattr(analyzer, "detect_language", detect)
    value = object()
    monkeypatch.setattr(analyzer, function, lambda *args, **kwargs: value)
    result = ReportAnalyzer(TEXT).analyze(include=[module])
    assert getattr(result, module) is value
    assert result.language is None
    assert len(result.warnings) == 1
    assert "English" in result.warnings[0] and module in result.warnings[0]
    assert "fr" in result.warnings[0]
    detect.assert_called_once_with(TEXT)


@pytest.mark.parametrize("code", ["en", "unknown"])
def test_english_and_unknown_languages_do_not_claim_non_english(code, monkeypatch):
    monkeypatch.setattr(analyzer, "detect_language", lambda text: LanguageResult(code, code))
    assert ReportAnalyzer(TEXT).analyze(include=["readability"]).warnings == []


def test_stats_only_does_not_add_language_detection(monkeypatch):
    detect = Mock(side_effect=AssertionError("language detection was not requested"))
    monkeypatch.setattr(analyzer, "detect_language", detect)
    result = ReportAnalyzer(TEXT).analyze(include=["stats"])
    assert result.stats is not None and result.warnings == []
    detect.assert_not_called()


def test_language_only_needs_no_english_warning(monkeypatch):
    monkeypatch.setattr(analyzer, "detect_language", lambda text: LanguageResult("es", "Spanish"))
    result = ReportAnalyzer(TEXT).analyze(include=["language"])
    assert result.language.code == "es" and result.warnings == []


def test_requested_language_and_readability_share_detection(monkeypatch):
    detect = Mock(return_value=LanguageResult("ar", "Arabic", .99))
    monkeypatch.setattr(analyzer, "detect_language", detect)
    result = ReportAnalyzer(TEXT).analyze(include=["language", "readability"])
    assert result.language.code == "ar"
    assert result.readability is not None and result.warnings
    detect.assert_called_once_with(TEXT)


def test_warnings_reach_all_exports_and_are_escaped(tmp_path):
    note = "English-only analysis <script>unsafe</script> [red]literal[/red]"
    result = AnalysisResult(warnings=[note])
    result.export(str(tmp_path / "report.json"))
    assert json.loads((tmp_path / "report.json").read_text(encoding="utf-8"))["warnings"] == [note]
    result.export(str(tmp_path / "report.csv"))
    with (tmp_path / "report.csv").open(encoding="utf-8", newline="") as handle:
        assert ["Warning", note] in list(csv.reader(handle))
    result.export(str(tmp_path / "report.html"))
    html = (tmp_path / "report.html").read_text(encoding="utf-8")
    assert "&lt;script&gt;unsafe&lt;/script&gt;" in html
    assert "<script>" not in html


def test_warning_text_is_visible_in_rich_and_plain_output(capsys):
    note = "English analysis warning [1]"
    result = AnalysisResult(warnings=[note])
    result.show()
    assert note in capsys.readouterr().out
    _print_plain(result)
    assert note in capsys.readouterr().out


def test_warning_lists_are_independent_and_empty_exports_stay_unchanged():
    first, second = AnalysisResult(), AnalysisResult()
    first.warnings.append("synthetic warning")
    assert second.warnings == []
    assert "warnings" not in second.to_dict()
