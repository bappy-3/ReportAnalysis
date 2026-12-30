"""DOCX extraction from small synthetic documents."""

import re
import sys

import pytest
from docx import Document

from report_analysis.loaders.docx_loader import load_docx


def test_docx_preserves_paragraph_order_and_skips_blank_paragraphs(tmp_path):
    path = tmp_path / "quarterly report.docx"
    document = Document()
    for text in ["First paragraph.", "", "   ", "Second paragraph."]:
        document.add_paragraph(text)
    document.save(path)
    assert load_docx(str(path)) == "First paragraph.\n\nSecond paragraph."


@pytest.mark.parametrize("paragraphs", [[], [""], ["   "]])
def test_empty_docx_has_no_text(tmp_path, paragraphs):
    path = tmp_path / "empty.docx"
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    document.save(path)
    assert load_docx(str(path)) == ""


def test_missing_docx_is_reported_before_optional_import(tmp_path, monkeypatch):
    path = tmp_path / "missing.docx"
    monkeypatch.setitem(sys.modules, "docx", None)
    with pytest.raises(FileNotFoundError, match=re.escape(str(path))):
        load_docx(str(path))


def test_docx_explains_missing_optional_dependency(tmp_path, monkeypatch):
    path = tmp_path / "report.docx"
    path.touch()
    monkeypatch.setitem(sys.modules, "docx", None)
    with pytest.raises(ImportError, match="pip install python-docx"):
        load_docx(str(path))
