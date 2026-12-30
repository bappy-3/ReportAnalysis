"""Tests for text inside DOCX tables."""

import pytest

from report_analysis.loaders.docx_loader import load_docx

docx = pytest.importorskip("docx")


def test_tables_are_read_in_document_order(tmp_path):
    document = docx.Document()
    document.add_paragraph("Before.")
    table = document.add_table(rows=2, cols=2)
    for row, values in zip(table.rows, [("Metric", "Value"), ("Revenue", "42")]):
        for cell, value in zip(row.cells, values):
            cell.text = value
    document.add_paragraph("After.")
    path = tmp_path / "table.docx"
    document.save(str(path))

    assert load_docx(str(path)) == "Before.\n\nMetric | Value\nRevenue | 42\n\nAfter."


def test_merged_cells_are_not_repeated(tmp_path):
    document = docx.Document()
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).merge(table.cell(0, 1)).text = "Total"
    path = tmp_path / "merged.docx"
    document.save(str(path))

    assert load_docx(str(path)) == "Total"
