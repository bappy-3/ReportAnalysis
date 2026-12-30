"""
DOCX loader using python-docx.

Extracts paragraph and table text from a .docx Word document, in document order.
"""

from __future__ import annotations

import os


def load_docx(path: str) -> str:
    """
    Extract text from a Microsoft Word (.docx) file.

    Args:
        path: Absolute or relative path to the .docx file.

    Returns:
        Text of all paragraphs and tables. Table cells are separated by " | ".

    Raises:
        FileNotFoundError: If the file doesn't exist.
        ImportError: If python-docx is not installed.

    Example:
        >>> from report_analysis.loaders.docx_loader import load_docx
        >>> text = load_docx("report.docx")
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"DOCX file not found: {path}")

    try:
        from docx import Document
    except ImportError:
        raise ImportError(
            "python-docx is required to load DOCX files. "
            "Install it with: pip install python-docx"
        )

    doc = Document(path)
    return "\n\n".join(_blocks(doc.element.body))


def _blocks(element):
    """Yield the text of each paragraph and table directly inside an XML element."""
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph

    for child in element.iterchildren():
        if child.tag == qn("w:p"):
            text = Paragraph(child, None).text
            if text.strip():
                yield text
        elif child.tag == qn("w:tbl"):
            rows = []
            for row in child.tr_lst:
                cells = (" ".join(_blocks(cell)) for cell in row.tc_lst)
                line = " | ".join(cell for cell in cells if cell)
                if line:
                    rows.append(line)
            if rows:
                yield "\n".join(rows)
