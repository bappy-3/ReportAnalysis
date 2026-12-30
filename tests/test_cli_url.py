"""Tests for CLI arguments when reports come from URLs."""

from click.testing import CliRunner

from report_analysis.cli import main
from report_analysis.loaders import url_loader

TEXT = "Revenue grew strongly this quarter. Customers were very happy with the product."


def test_compare_accepts_two_urls(monkeypatch):
    monkeypatch.setattr(url_loader, "load_url", lambda url: TEXT)
    args = ["compare", "--url1", "https://example.com/a", "--url2", "https://example.com/b"]
    assert CliRunner().invoke(main, args).exit_code == 0


def test_compare_needs_two_reports():
    assert CliRunner().invoke(main, ["compare", "only one report"]).exit_code == 2


def test_summarize_accepts_url_only(monkeypatch):
    monkeypatch.setattr(url_loader, "load_url", lambda url: TEXT)
    args = ["summarize", "--url", "https://example.com/a"]
    assert CliRunner().invoke(main, args).exit_code == 0
