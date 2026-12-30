"""Tests for the URL loader (no network access)."""

from types import SimpleNamespace

import pytest

from report_analysis.loaders.url_loader import load_url

requests = pytest.importorskip("requests")
pytest.importorskip("bs4")


def _fake(content_type, body):
    response = SimpleNamespace(
        headers={"Content-Type": content_type}, text=body, raise_for_status=lambda: None
    )
    return lambda *args, **kwargs: response


def test_html_page_is_loaded(monkeypatch):
    monkeypatch.setattr(requests, "get", _fake("text/html; charset=utf-8", "<p>Hello</p>"))
    assert load_url("https://example.com") == "Hello"


def test_pdf_response_is_rejected(monkeypatch):
    monkeypatch.setattr(requests, "get", _fake("application/pdf", "%PDF-1.7"))
    with pytest.raises(ValueError, match="application/pdf"):
        load_url("https://example.com/report.pdf")
