"""Tests for text statistics module."""
import pytest
from report_analysis.core.stats import compute_stats

TEXT = "Hello world. This is a test. The quick brown fox jumps over the lazy dog."


def test_word_count():
    r = compute_stats(TEXT)
    assert r.word_count > 0


def test_sentence_count():
    r = compute_stats(TEXT)
    assert r.sentence_count >= 3


def test_unique_words_lte_total():
    r = compute_stats(TEXT)
    assert r.unique_word_count <= r.word_count


def test_vocabulary_richness_range():
    r = compute_stats(TEXT)
    assert 0.0 <= r.vocabulary_richness <= 1.0


def test_reading_time_label():
    long_text = " ".join(["word"] * 400)
    r = compute_stats(long_text)
    assert "min" in r.reading_time_label


def test_empty_text():
    r = compute_stats("")
    assert r.word_count == 0
    assert r.reading_time_label == "0 sec"


def test_result_to_dict():
    r = compute_stats(TEXT)
    d = r.to_dict()
    for key in ("word_count", "sentence_count", "reading_time_label", "vocabulary_richness"):
        assert key in d
