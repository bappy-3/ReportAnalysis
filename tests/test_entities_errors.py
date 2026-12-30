"""Tests for named entity failures."""

import nltk
import pytest

from report_analysis.core import entities


def test_missing_nltk_data_is_reported(monkeypatch):
    def missing(*args, **kwargs):
        raise LookupError("Resource maxent_ne_chunker_tab not found.")

    monkeypatch.setattr(entities, "_ensure_nltk_data", lambda: None)
    monkeypatch.setattr(nltk, "word_tokenize", str.split)
    monkeypatch.setattr(nltk, "pos_tag", missing)

    with pytest.warns(RuntimeWarning, match="maxent_ne_chunker_tab"):
        result = entities.extract_entities("Ada Lovelace visited London.")
    assert result.entities == {}
