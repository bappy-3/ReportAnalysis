"""
Keyword extraction module.

Combines two complementary approaches:
  1. TF-IDF (scikit-learn) — scores individual terms by importance
  2. RAKE (rake-nltk) — extracts multi-word keyphrases

Returns ranked lists of both single keywords and keyphrases.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class KeywordsResult:
    """Structured keyword extraction result."""
    tfidf_keywords: List[Tuple[str, float]] = field(default_factory=list)
    rake_phrases: List[Tuple[str, float]] = field(default_factory=list)

    @property
    def top_keywords(self) -> List[str]:
        """Return top TF-IDF keywords as plain list."""
        return [kw for kw, _ in self.tfidf_keywords]

    @property
    def top_phrases(self) -> List[str]:
        """Return top RAKE phrases as plain list."""
        return [ph for ph, _ in self.rake_phrases]

    def to_dict(self) -> dict:
        return {
            "tfidf_keywords": [{"word": kw, "score": round(sc, 4)} for kw, sc in self.tfidf_keywords],
            "rake_phrases": [{"phrase": ph, "score": round(sc, 4)} for ph, sc in self.rake_phrases],
        }


def _tfidf_keywords(text: str, top_n: int = 20) -> List[Tuple[str, float]]:
    """Extract keywords using TF-IDF on a single document (uses sublinear TF)."""
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
    except ImportError:
        return _fallback_frequency_keywords(text, top_n)

    # Treat the document as a "corpus" by chunking into sentences
    sentences = re.split(r'[.!?\n]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

    if len(sentences) < 2:
        sentences = [text]

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 1),
            sublinear_tf=True,
            max_features=200,
        )
        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()
        # Sum scores across all sentences
        scores = tfidf_matrix.sum(axis=0).A1
        ranked = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
        return [(word, float(score)) for word, score in ranked[:top_n] if score > 0]
    except Exception:
        return _fallback_frequency_keywords(text, top_n)


def _fallback_frequency_keywords(text: str, top_n: int = 20) -> List[Tuple[str, float]]:
    """Simple word frequency fallback when scikit-learn is unavailable."""
    import re
    from collections import Counter
    STOPWORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "was", "are", "were", "be", "been",
        "has", "have", "had", "that", "this", "it", "as", "not", "its", "their",
        "which", "we", "our", "they", "he", "she", "you", "i", "will", "would",
        "can", "could", "may", "might", "shall", "should",
    }
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    filtered = [w for w in words if w not in STOPWORDS]
    freq = Counter(filtered)
    total = sum(freq.values()) or 1
    return [(w, c / total) for w, c in freq.most_common(top_n)]


def _ensure_nltk_data():
    """Download the NLTK data RAKE needs, if not already present."""
    import nltk
    for path, name in [
        ("corpora/stopwords", "stopwords"),
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
    ]:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(name, quiet=True)


def _rake_phrases(text: str, top_n: int = 20) -> List[Tuple[str, float]]:
    """Extract keyphrases using RAKE algorithm."""
    try:
        from rake_nltk import Rake
        _ensure_nltk_data()
        r = Rake()
        r.extract_keywords_from_text(text)
        ranked = r.get_ranked_phrases_with_scores()
        return [(phrase, float(score)) for score, phrase in ranked[:top_n]]
    except ImportError:
        return []
    except Exception:
        return []


def extract_keywords(text: str, top_n: int = 20) -> KeywordsResult:
    """
    Extract keywords and keyphrases from the text.

    Args:
        text: Input text.
        top_n: Maximum number of keywords/phrases to return.

    Returns:
        KeywordsResult with tfidf_keywords and rake_phrases lists.

    Example:
        >>> from report_analysis.core.keywords import extract_keywords
        >>> result = extract_keywords("Quarterly revenue increased by 30% due to new markets.")
        >>> result.top_keywords[:3]
        ['revenue', 'quarterly', 'markets']
    """
    if top_n < 1:
        raise ValueError("top_n must be at least 1")

    return KeywordsResult(
        tfidf_keywords=_tfidf_keywords(text, top_n),
        rake_phrases=_rake_phrases(text, top_n),
    )
