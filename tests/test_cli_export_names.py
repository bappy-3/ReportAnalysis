"""Default export names reflect the input actually analyzed."""

from pathlib import Path

from click.testing import CliRunner
import pytest

from report_analysis.cli import main
from report_analysis.loaders import url_loader


TEXT = "Revenue grew this quarter. Customers bought more products."


@pytest.mark.parametrize("source", ["stdin", "url", "file"])
@pytest.mark.parametrize("format_", ["json", "csv", "html"])
def test_default_export_name(source, format_, monkeypatch):
    monkeypatch.setattr(url_loader, "load_url", lambda url: TEXT)
    runner = CliRunner()
    with runner.isolated_filesystem():
        Path("report.txt").write_text(TEXT, encoding="utf-8")
        args = ["analyze", "--include", "stats", "--export", format_]
        if source == "url":
            args += ["--url", "https://example.com/report"]
        elif source == "file":
            args += ["report.txt"]
        result = runner.invoke(main, args, input=TEXT)
        assert result.exit_code == 0, result.output
        expected = f"report_analysis.{format_}" if source == "file" else f"analysis.{format_}"
        assert Path(expected).is_file()
        assert not Path(f"analysis_analysis.{format_}").exists()


@pytest.mark.parametrize("source", ["stdin", "url", "file"])
def test_explicit_export_name_is_preserved(source, monkeypatch):
    monkeypatch.setattr(url_loader, "load_url", lambda url: TEXT)
    runner = CliRunner()
    with runner.isolated_filesystem():
        Path("report.txt").write_text(TEXT, encoding="utf-8")
        args = ["analyze", "--include", "stats", "--export", "json", "--output", "custom.json"]
        if source == "url":
            args += ["--url", "https://example.com/report"]
        elif source == "file":
            args += ["report.txt"]
        result = runner.invoke(main, args, input=TEXT)
        assert result.exit_code == 0, result.output
        assert Path("custom.json").is_file()
        assert not Path("analysis.json").exists()
        assert not Path("report_analysis.json").exists()


def test_url_takes_precedence_over_source_when_naming_export(monkeypatch):
    monkeypatch.setattr(url_loader, "load_url", lambda url: TEXT)
    runner = CliRunner()
    with runner.isolated_filesystem():
        result = runner.invoke(main, ["analyze", "unused.txt", "--url", "https://example.com/report",
                                      "--include", "stats", "--export", "json"])
        assert result.exit_code == 0, result.output
        assert Path("analysis.json").is_file()
        assert not Path("unused_analysis.json").exists()
