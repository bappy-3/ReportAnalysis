"""Analyze a short report and export it as HTML.

Run with: python examples/basic_usage.py
"""

from report_analysis import ReportAnalyzer

TEXT = (
    "The quarterly results exceeded all expectations. Revenue grew by 30 percent. "
    "The team expanded into two new markets and customer satisfaction improved."
)

result = ReportAnalyzer(TEXT).analyze()
result.show()
result.export("analysis.html")
