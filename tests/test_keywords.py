"""Tests for keyword extraction module."""
import pytest
from report_analysis.core.keywords import extract_keywords

TEXT = (
    "The quarterly financial report showed unprecedented revenue growth. "
    "Revenue increased by thirty percent due to expansion into new markets. "
    "Customer acquisition was driven by targeted marketing campaigns and "
    "innovative product launches across multiple business divisions."
)


def test_keywords_extracted():
    result = extract_keywords(TEXT, top_n=10)
    assert len(result.tfidf_keywords) > 0


def test_keywords_are_strings():
    result = extract_keywords(TEXT)
    for kw, score in result.tfidf_keywords:
        assert isinstance(kw, str)
        assert isinstance(score, float)


def test_top_keywords_property():
    result = extract_keywords(TEXT, top_n=5)
    top = result.top_keywords
    assert isinstance(top, list)
    assert all(isinstance(k, str) for k in top)


def test_result_to_dict():
    result = extract_keywords(TEXT)
    d = result.to_dict()
    assert "tfidf_keywords" in d
    assert "rake_phrases" in d


def test_relevant_word_in_keywords():
    result = extract_keywords(TEXT, top_n=20)
    # "revenue" or "financial" should appear in top keywords
    top = [kw.lower() for kw in result.top_keywords]
    assert any(w in top for w in ["revenue", "financial", "report", "quarterly", "growth"])
