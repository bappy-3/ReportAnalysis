"""
ReportAnalyzer — High-level public API for report analysis.

Usage:
    from report_analysis import ReportAnalyzer

    # From a text string
    ra = ReportAnalyzer("The quarterly results exceeded all expectations.")
    result = ra.analyze()
    result.show()

    # From a file
    ra = ReportAnalyzer("path/to/report.pdf")
    result = ra.analyze(include=["sentiment", "keywords", "summary"])
    result.export("results.json")

    # From a URL
    ra = ReportAnalyzer(url="https://example.com/report")
    result = ra.analyze()
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List, Optional

from report_analysis.core.sentiment import SentimentResult, analyze_sentiment
from report_analysis.core.readability import ReadabilityResult, analyze_readability
from report_analysis.core.keywords import KeywordsResult, extract_keywords
from report_analysis.core.summary import SummaryResult, summarize
from report_analysis.core.stats import StatsResult, compute_stats
from report_analysis.core.entities import EntitiesResult, extract_entities
from report_analysis.core.language import LanguageResult, detect_language
from report_analysis.core.comparison import ComparisonResult, compare_reports


# All available analysis modules
ALL_MODULES = ["stats", "language", "sentiment", "readability", "keywords", "summary", "entities"]
_ENGLISH_MODULES = {"sentiment", "readability", "keywords", "summary", "entities"}


def _looks_like_missing_file(source: str) -> bool:
    """Tell a mistyped file path apart from raw report text."""
    if "\n" in source or not source.lower().endswith((".txt", ".md", ".pdf", ".docx", ".doc")):
        return False
    return " " not in source or ("/" in source or "\\" in source) and len(source) < 260


@dataclass
class AnalysisResult:
    """
    The result of a full report analysis.

    Attributes:
        text: The source text that was analyzed.
        stats: Text statistics (word count, reading time, etc.).
        language: Detected language.
        sentiment: Sentiment analysis scores.
        readability: Readability scores (Flesch, Gunning Fog, etc.).
        keywords: Extracted keywords and keyphrases.
        summary: Extractive summary.
        entities: Named entities (people, orgs, locations).
        warnings: Limitations of the requested analysis.
    """
    text: str = ""
    stats: Optional[StatsResult] = None
    language: Optional[LanguageResult] = None
    sentiment: Optional[SentimentResult] = None
    readability: Optional[ReadabilityResult] = None
    keywords: Optional[KeywordsResult] = None
    summary: Optional[SummaryResult] = None
    entities: Optional[EntitiesResult] = None
    warnings: List[str] = field(default_factory=list)

    def show(self) -> None:
        """Print a rich formatted report to the terminal."""
        from report_analysis.output.formatter import show_results
        show_results(self)

    def export(self, output_path: str) -> str:
        """
        Export results to JSON, CSV, or HTML based on file extension.

        Args:
            output_path: File path ending in .json, .csv, or .html

        Returns:
            Absolute path of the exported file.

        Example:
            result.export("analysis.json")
            result.export("analysis.html")
        """
        from report_analysis.output.exporter import export_json, export_csv, export_html
        ext = os.path.splitext(output_path)[1].lower()
        if ext == ".json":
            return export_json(self, output_path)
        elif ext == ".csv":
            return export_csv(self, output_path)
        elif ext == ".html":
            return export_html(self, output_path)
        else:
            raise ValueError(f"Unsupported export format '{ext}'. Use .json, .csv, or .html")

    def to_dict(self) -> dict:
        """Return the full analysis as a Python dictionary."""
        from report_analysis.output.exporter import _result_to_dict
        return _result_to_dict(self)


class ReportAnalyzer:
    """
    Main entry point for report analysis.

    Accepts text, file path (PDF/DOCX/TXT), or URL.

    Args:
        source: Raw text string OR path to file (.txt/.pdf/.docx).
        url: URL to fetch text from (used if source is not given).

    Example:
        >>> from report_analysis import ReportAnalyzer
        >>> ra = ReportAnalyzer("Revenue grew by 30% this quarter.")
        >>> result = ra.analyze()
        >>> print(result.sentiment.label)
        'positive'
    """

    def __init__(self, source: str = "", *, url: str = ""):
        self._source = source
        self._url = url
        self._text: Optional[str] = None

    def _load_text(self) -> str:
        """Load text from the configured source."""
        if self._url:
            from report_analysis.loaders.url_loader import load_url
            return load_url(self._url)

        if not self._source:
            raise ValueError("Provide a text string, file path, or url= keyword argument.")

        source = self._source.strip()

        # File-based loading
        if os.path.isfile(source):
            ext = os.path.splitext(source)[1].lower()
            if ext == ".pdf":
                from report_analysis.loaders.pdf_loader import load_pdf
                return load_pdf(source)
            elif ext == ".doc":
                raise ValueError(
                    "Legacy .doc files are not supported. Save the file as .docx and try again."
                )
            elif ext == ".docx":
                from report_analysis.loaders.docx_loader import load_docx
                return load_docx(source)
            else:
                from report_analysis.loaders.text_loader import load_text
                return load_text(source)

        if _looks_like_missing_file(source):
            raise FileNotFoundError(f"Report file not found: {source}")

        # Raw text string
        return source

    @property
    def text(self) -> str:
        """Return the loaded text, loading it if not yet done."""
        if self._text is None:
            self._text = self._load_text()
        return self._text

    def analyze(
        self,
        include: Optional[List[str]] = None,
        summary_sentences: int = 5,
        top_keywords: int = 20,
    ) -> AnalysisResult:
        """
        Run the analysis pipeline and return an AnalysisResult.

        Args:
            include: List of modules to run. Defaults to all.
                     Options: "stats", "language", "sentiment",
                              "readability", "keywords", "summary", "entities"
            summary_sentences: Number of sentences in the summary (default 5).
            top_keywords: Number of keywords to extract (default 20).

        Returns:
            AnalysisResult with populated fields for each requested module.

        Example:
            >>> result = ra.analyze(include=["sentiment", "keywords"])
            >>> print(result.sentiment.label)
        """
        modules = set(include) if include else set(ALL_MODULES)
        unknown = modules - set(ALL_MODULES)
        if unknown:
            raise ValueError(
                f"Unknown module(s): {', '.join(sorted(unknown))}. "
                f"Choose from: {', '.join(ALL_MODULES)}"
            )
        text = self.text

        result = AnalysisResult(text=text)

        if "stats" in modules:
            result.stats = compute_stats(text)

        english_modules = modules & _ENGLISH_MODULES
        if "language" in modules or english_modules:
            language = detect_language(text)
            if "language" in modules:
                result.language = language
            if english_modules and language.code.lower() not in {"en", "unknown", ""}:
                result.warnings.append(
                    f"These modules assume English and may be unreliable for detected language "
                    f"'{language.code}': {', '.join(sorted(english_modules))}."
                )

        if "sentiment" in modules:
            result.sentiment = analyze_sentiment(text)

        if "readability" in modules:
            result.readability = analyze_readability(text)

        if "keywords" in modules:
            result.keywords = extract_keywords(text, top_n=top_keywords)

        if "summary" in modules:
            result.summary = summarize(text, num_sentences=summary_sentences)

        if "entities" in modules:
            result.entities = extract_entities(text)

        return result

    def compare_with(self, other: "ReportAnalyzer") -> ComparisonResult:
        """
        Compare this report with another ReportAnalyzer instance.

        Args:
            other: Another ReportAnalyzer instance.

        Returns:
            ComparisonResult with similarity score and word-level insights.

        Example:
            >>> ra1 = ReportAnalyzer("Q1 revenue was strong.")
            >>> ra2 = ReportAnalyzer("Q2 sales declined.")
            >>> result = ra1.compare_with(ra2)
            >>> print(result.similarity_score)
        """
        return compare_reports(self.text, other.text)
