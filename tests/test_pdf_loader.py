"""PDF extraction contract without external documents or network access."""

import re
import sys
from unittest.mock import MagicMock

import pytest

from report_analysis.loaders.pdf_loader import load_pdf


def test_pdf_extracts_pages_in_order_and_closes_document(tmp_path, monkeypatch):
    path = tmp_path / "quarterly report.pdf"
    path.touch()
    pdfplumber = MagicMock()
    document = pdfplumber.open.return_value.__enter__.return_value
    document.pages = [MagicMock(), MagicMock(), MagicMock()]
    for page, text in zip(document.pages, ["First page.", None, "Second page."]):
        page.extract_text.return_value = text
    monkeypatch.setitem(sys.modules, "pdfplumber", pdfplumber)

    assert load_pdf(str(path)) == "First page.\n\nSecond page."
    pdfplumber.open.assert_called_once_with(str(path))
    for page in document.pages:
        page.extract_text.assert_called_once_with()
    pdfplumber.open.return_value.__exit__.assert_called_once_with(None, None, None)


@pytest.mark.parametrize("page_texts", [[], [None], [""]])
def test_pdf_without_text_is_empty(tmp_path, monkeypatch, page_texts):
    path = tmp_path / "empty.pdf"
    path.touch()
    pdfplumber = MagicMock()
    document = pdfplumber.open.return_value.__enter__.return_value
    document.pages = [MagicMock() for _ in page_texts]
    for page, text in zip(document.pages, page_texts):
        page.extract_text.return_value = text
    monkeypatch.setitem(sys.modules, "pdfplumber", pdfplumber)
    assert load_pdf(str(path)) == ""


def test_missing_pdf_is_reported_before_optional_import(tmp_path, monkeypatch):
    path = tmp_path / "missing.pdf"
    monkeypatch.setitem(sys.modules, "pdfplumber", None)
    with pytest.raises(FileNotFoundError, match=re.escape(str(path))):
        load_pdf(str(path))


def test_pdf_explains_missing_optional_dependency(tmp_path, monkeypatch):
    path = tmp_path / "report.pdf"
    path.touch()
    monkeypatch.setitem(sys.modules, "pdfplumber", None)
    with pytest.raises(ImportError, match="pip install pdfplumber"):
        load_pdf(str(path))
