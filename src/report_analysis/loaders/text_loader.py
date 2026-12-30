"""
Plain text file loader.

Reads from a .txt file or accepts raw string input directly.
"""

from __future__ import annotations

import os


def load_text(source: str) -> str:
    """
    Load text from a file path or return raw string as-is.

    Args:
        source: Either a file path (.txt) or a raw text string.

    Returns:
        The text content as a string.

    Raises:
        FileNotFoundError: If a path is given but the file doesn't exist.

    Example:
        >>> from report_analysis.loaders.text_loader import load_text
        >>> text = load_text("report.txt")
        >>> text = load_text("This is my report text.")
    """
    # Heuristic: if it looks like a path and the file exists, read it
    if len(source) < 512 and (source.endswith(".txt") or os.path.isfile(source)):
        if not os.path.isfile(source):
            raise FileNotFoundError(f"File not found: {source}")
        with open(source, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    # Otherwise treat it as raw text
    return source
