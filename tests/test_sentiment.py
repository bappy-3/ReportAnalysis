"""Tests for sentiment analysis module."""
import pytest

from report_analysis.core.sentiment import analyze_sentiment

POSITIVE_TEXT = "The quarterly results exceeded all expectations. Revenue soared and profits hit record highs."
NEGATIVE_TEXT = "The company suffered massive losses. The financial results were devastating and dismal."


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


def test_neutral_empty_text():
    result = analyze_sentiment("")
    assert result.label == "neutral"


def test_result_to_dict():
    result = analyze_sentiment(POSITIVE_TEXT)
    d = result.to_dict()
    for key in ("label", "compound", "positive", "negative", "neutral"):
        assert key in d


def test_scores_sum_to_roughly_one():
    result = analyze_sentiment(POSITIVE_TEXT)
    total = result.positive + result.negative + result.neutral
    assert abs(total - 1.0) < 0.01


def test_repeating_a_sentence_does_not_saturate_sentiment():
    sentence = "The results were good."
    single = analyze_sentiment(sentence)
    repeated = analyze_sentiment(" ".join([sentence] * 100))
    for field in ("compound", "positive", "negative", "neutral"):
        assert getattr(repeated, field) == pytest.approx(getattr(single, field))
    assert repeated.confidence == single.confidence


def test_mixed_document_averages_sentence_scores():
    sentences = ["I love this result!", "I hate this result.", "The report is on the desk."]
    individual = [analyze_sentiment(sentence) for sentence in sentences]
    combined = analyze_sentiment(" ".join(sentences))
    for field in ("compound", "positive", "negative", "neutral"):
        expected = sum(getattr(result, field) for result in individual) / len(individual)
        assert getattr(combined, field) == pytest.approx(expected)


def test_single_sentence_keeps_vader_scores():
    from nltk.sentiment import SentimentIntensityAnalyzer

    text = "The results were good!"
    actual = analyze_sentiment(text)
    expected = SentimentIntensityAnalyzer().polarity_scores(text)
    assert actual.compound == expected["compound"]
    assert actual.positive == expected["pos"]
    assert actual.negative == expected["neg"]
    assert actual.neutral == expected["neu"]


def test_whitespace_only_is_neutral():
    result = analyze_sentiment(" \t\n ")
    assert (result.label, result.compound, result.neutral, result.confidence) == (
        "neutral", 0.0, 1.0, "low"
    )
