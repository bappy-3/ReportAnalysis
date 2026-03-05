"""
DOCX loader using python-docx.

Extracts all paragraph text from a .docx Word document.
"""

from __future__ import annotations

import os


def load_docx(path: str) -> str:
    """
    Extract text from a Microsoft Word (.docx) file.

    Args:
        path: Absolute or relative path to the .docx file.

    Returns:
        Extracted text content from all paragraphs.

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
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(paragraphs)
