"""Tests for sentence splitting."""

import pytest

from report_analysis.core.readability import analyze_readability
from report_analysis.core.sentences import split_sentences
from report_analysis.core.stats import compute_stats


@pytest.mark.parametrize("text", [
    "Revenue grew 3.5 percent.",
    "We met Dr. Smith yesterday.",
    "Acme Inc. reported a profit.",
    "Sales in the U.S. rose sharply.",
])
def test_single_sentence_is_not_split(text):
    assert split_sentences(text) == [text]
    assert compute_stats(text).sentence_count == 1


def test_real_boundaries_are_kept():
    text = 'Costs fell at Acme Inc. The team said "Great!" Was it enough?'
    assert len(split_sentences(text)) == 3


def test_readability_is_not_affected_by_decimals():
    with_decimal = analyze_readability("Revenue grew 3.5 percent this year.")
    without = analyze_readability("Revenue grew 35 percent this year.")
    assert with_decimal.flesch_reading_ease == without.flesch_reading_ease
