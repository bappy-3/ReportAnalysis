"""Tests for sentiment analysis module."""
import pytest
from report_analysis.core.sentiment import analyze_sentiment


POSITIVE_TEXT = "The quarterly results exceeded all expectations. Revenue soared and profits hit record highs."
NEGATIVE_TEXT = "The company suffered massive losses. The financial results were devastating and dismal."
NEUTRAL_TEXT = "The document contains information about the project."


def test_positive_sentiment():
    result = analyze_sentiment(POSITIVE_TEXT)
    assert result.label == "positive"
    assert result.compound > 0
    assert result.positive > result.negative
    assert result.confidence in ("high", "medium", "low")


def test_negative_sentiment():
    result = analyze_sentiment(NEGATIVE_TEXT)
    assert result.label == "negative"
    assert result.compound < 0
    assert result.negative > result.positive


def test_neutral_empty_text():
    result = analyze_sentiment("")
    assert result.label == "neutral"


def test_result_to_dict():
    result = analyze_sentiment(POSITIVE_TEXT)
    d = result.to_dict()
    assert "label" in d
    assert "compound" in d
    assert "positive" in d
    assert "negative" in d
    assert "neutral" in d


def test_scores_sum_to_roughly_one():
    result = analyze_sentiment(POSITIVE_TEXT)
    # VADER pos+neg+neu should roughly equal 1
    total = result.positive + result.negative + result.neutral
    assert abs(total - 1.0) < 0.01
