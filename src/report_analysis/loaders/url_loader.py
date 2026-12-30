"""
URL loader using requests + BeautifulSoup.

Fetches a web page and extracts its visible text content.
"""

from __future__ import annotations

from report_analysis._version import __version__


def load_url(url: str) -> str:
    """
    Fetch and extract text content from a web URL.

    Args:
        url: The URL to fetch text from.

    Returns:
        Extracted visible text from the web page.

    Raises:
        ImportError: If requests or beautifulsoup4 is not installed.
        ValueError: If the URL could not be fetched.

    Example:
        >>> from report_analysis.loaders.url_loader import load_url
        >>> text = load_url("https://example.com/annual-report")
    """
    try:
        import requests
    except ImportError:
        raise ImportError(
            "requests is required to load from URLs. "
            "Install it with: pip install requests"
        )

    try:
        from bs4 import BeautifulSoup
    except ImportError:
        raise ImportError(
            "beautifulsoup4 is required to parse web pages. "
            "Install it with: pip install beautifulsoup4"
        )

    try:
        headers = {
            "User-Agent": (
                f"Mozilla/5.0 (compatible; ReportAnalysis/{__version__}; "
                "+https://github.com/bappy-3/ReportAnalysis)"
            )
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except Exception as e:
        raise ValueError(f"Failed to fetch URL '{url}': {e}")

    mime = response.headers.get("Content-Type", "").split(";")[0].strip().lower()
    if mime and not (mime.startswith("text/") or mime in ("application/xhtml+xml", "application/xml")):
        raise ValueError(
            f"URL '{url}' returned '{mime}', not a text page. "
            "Download the file and analyze it by path."
        )

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove script, style, nav, header, footer
    for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
        tag.decompose()

    # Extract text
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)
