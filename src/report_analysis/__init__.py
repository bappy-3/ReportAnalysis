"""
ReportAnalysis — A comprehensive Python package for analyzing reports.

Supports sentiment analysis, readability scoring, keyword extraction,
summarization, named entity recognition, language detection, and more.
Also supports loading from plain text, PDF, DOCX, and URLs.

Quick Start:
    from report_analysis import ReportAnalyzer

    ra = ReportAnalyzer("path/to/report.pdf")
    result = ra.analyze()
    result.show()
"""

from report_analysis.analyzer import ReportAnalyzer
from report_analysis._version import __version__

__all__ = ["ReportAnalyzer", "__version__"]
