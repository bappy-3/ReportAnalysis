"""
Named Entity Recognition (NER) module.

Uses NLTK's ne_chunk with averaged_perceptron_tagger to find:
  - PERSON  — names of people
  - ORGANIZATION — company/institution names
  - GPE — geopolitical entities (countries, cities)
  - FACILITY, LOCATION, DATE, TIME, MONEY, PERCENT, etc.

Returns an empty result with a RuntimeWarning if NLTK data is unavailable.
"""

from __future__ import annotations

import warnings
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class EntitiesResult:
    """Structured NER result."""
    entities: Dict[str, List[str]] = field(default_factory=dict)

    @property
    def people(self) -> List[str]:
        return self.entities.get("PERSON", [])

    @property
    def organizations(self) -> List[str]:
        return self.entities.get("ORGANIZATION", [])

    @property
    def locations(self) -> List[str]:
        return self.entities.get("GPE", []) + self.entities.get("LOCATION", [])

    @property
    def all_entities(self) -> List[str]:
        return [e for ents in self.entities.values() for e in ents]

    def to_dict(self) -> dict:
        return {"entities": self.entities}


def _ensure_nltk_data():
    import nltk
    for resource in [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("taggers/averaged_perceptron_tagger", "averaged_perceptron_tagger"),
        ("taggers/averaged_perceptron_tagger_eng", "averaged_perceptron_tagger_eng"),
        ("chunkers/maxent_ne_chunker", "maxent_ne_chunker"),
        ("chunkers/maxent_ne_chunker_tab", "maxent_ne_chunker_tab"),
        ("corpora/words", "words"),
    ]:
        try:
            nltk.data.find(resource[0])
        except LookupError:
            nltk.download(resource[1], quiet=True)


def extract_entities(text: str) -> EntitiesResult:
    """
    Extract named entities from the text.

    Args:
        text: Input text.

    Returns:
        EntitiesResult with entities grouped by type.

    Example:
        >>> from report_analysis.core.entities import extract_entities
        >>> result = extract_entities("Apple Inc. was founded by Steve Jobs in Cupertino.")
        >>> result.organizations
        ['Apple Inc.']
        >>> result.people
        ['Steve Jobs']
    """
    try:
        _ensure_nltk_data()
        import nltk

        # Try punkt_tab first, fall back to punkt
        try:
            sentences = nltk.sent_tokenize(text)
        except Exception:
            import re
            sentences = re.split(r'[.!?]+', text)

        entities: Dict[str, List[str]] = defaultdict(list)

        for sentence in sentences:
            try:
                tokens = nltk.word_tokenize(sentence)
                tagged = nltk.pos_tag(tokens)
                chunked = nltk.ne_chunk(tagged, binary=False)

                for subtree in chunked:
                    if hasattr(subtree, 'label'):
                        entity_name = " ".join(word for word, tag in subtree.leaves())
                        entity_type = subtree.label()
                        if entity_name not in entities[entity_type]:
                            entities[entity_type].append(entity_name)
            except LookupError:
                raise  # missing data affects every sentence
            except Exception:
                continue

        return EntitiesResult(entities=dict(entities))

    except Exception as error:
        warnings.warn(
            f"Named entity recognition failed, so no entities are reported. {error}",
            RuntimeWarning,
            stacklevel=2,
        )
        return EntitiesResult(entities={})


