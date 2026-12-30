"""Tests for module selection."""

import pytest

from report_analysis import ReportAnalyzer


def test_unknown_module_is_rejected():
    with pytest.raises(ValueError, match="sentimant"):
        ReportAnalyzer("Some report text.").analyze(include=["sentimant"])
