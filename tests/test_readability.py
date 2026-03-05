"""Tests for readability analysis module."""
import pytest
from report_analysis.core.readability import analyze_readability

SIMPLE_TEXT = "The cat sat on the mat. The dog ran fast."
COMPLEX_TEXT = (
    "The implementation of multifaceted organizational restructuring initiatives "
    "necessitates comprehensive reconsideration of existing computational paradigms "
    "within contemporary institutional frameworks and administrative hierarchies."
)


def test_simple_text_high_ease():
    r = analyze_readability(SIMPLE_TEXT)
    assert r.flesch_reading_ease > 60, "Simple text should score high readability"


def test_complex_text_low_ease():
    r = analyze_readability(COMPLEX_TEXT)
    assert r.flesch_reading_ease < 50, "Complex text should score low readability"


def test_scores_are_non_negative():
    r = analyze_readability(SIMPLE_TEXT)
    assert r.flesch_reading_ease >= 0
    assert r.flesch_kincaid_grade >= 0
    assert r.gunning_fog >= 0
    assert r.smog_index >= 0
    assert r.automated_readability_index >= 0


def test_result_to_dict():
    r = analyze_readability(SIMPLE_TEXT)
    d = r.to_dict()
    for key in ("flesch_reading_ease", "flesch_kincaid_grade", "gunning_fog",
                "smog_index", "automated_readability_index", "reading_ease_label", "grade_level"):
        assert key in d


def test_ease_label_is_string():
    r = analyze_readability(SIMPLE_TEXT)
    assert isinstance(r.reading_ease_label, str)
    assert len(r.reading_ease_label) > 0
