"""Tests for count validation."""

import pytest

from report_analysis.core.keywords import extract_keywords
from report_analysis.core.summary import summarize


@pytest.mark.parametrize("count", [0, -1])
def test_counts_must_be_positive(count):
    with pytest.raises(ValueError):
        summarize("A sentence that is long enough.", num_sentences=count)
    with pytest.raises(ValueError):
        extract_keywords("A sentence that is long enough.", top_n=count)
