"""
PDF loader using pdfplumber.

Extracts all text from every page of a PDF file.
"""

from __future__ import annotations

import os


def load_pdf(path: str) -> str:
    """
    Extract text from a PDF file.

    Args:
        path: Absolute or relative path to the .pdf file.

    Returns:
        Extracted text content from all pages.

    Raises:
        FileNotFoundError: If the PDF file doesn't exist.
        ImportError: If pdfplumber is not installed.

    Example:
        >>> from report_analysis.loaders.pdf_loader import load_pdf
        >>> text = load_pdf("annual_report.pdf")
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"PDF file not found: {path}")

    try:
        import pdfplumber
    except ImportError:
        raise ImportError(
            "pdfplumber is required to load PDF files. "
            "Install it with: pip install pdfplumber"
        )

    pages_text = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text)

    return "\n\n".join(pages_text)
