"""
Extractive summarization module.

Scores sentences by the TF-IDF weight of the keywords they contain,
then returns the top N highest-scoring sentences in their original order.
No external API needed — works offline.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

from report_analysis.core.sentences import split_sentences


@dataclass
class SummaryResult:
    """Structured summarization result."""
    sentences: List[str] = field(default_factory=list)
    num_sentences_original: int = 0
    reduction_ratio: float = 0.0

    @property
    def text(self) -> str:
        """Return the summary as a single joined string."""
        return " ".join(self.sentences)

    def to_dict(self) -> dict:
        return {
            "summary": self.text,
            "sentences": self.sentences,
            "num_sentences_original": self.num_sentences_original,
            "reduction_ratio": round(self.reduction_ratio, 3),
        }


def _split_sentences(text: str) -> List[str]:
    """Split text into sentences, dropping very short fragments."""
    return [s.strip() for s in split_sentences(text) if len(s.strip()) > 10]


def _word_freq(text: str) -> dict:
    """Compute normalized word-frequency scores."""
    STOPWORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "was", "are", "were", "be", "been",
        "has", "have", "had", "that", "this", "it", "as", "not", "its", "their",
        "which", "we", "our", "they", "he", "she", "you", "i", "will", "would",
        "can", "could", "may", "might", "shall", "should",
    }
    from collections import Counter
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    filtered = [w for w in words if w not in STOPWORDS]
    freq = Counter(filtered)
    max_freq = max(freq.values(), default=1)
    return {w: c / max_freq for w, c in freq.items()}


def summarize(text: str, num_sentences: int = 5) -> SummaryResult:
    """
    Produce an extractive summary of the input text.

    Args:
        text: Input text to summarize.
        num_sentences: Number of sentences to include in summary.

    Returns:
        SummaryResult with selected sentences and metadata.

    Example:
        >>> from report_analysis.core.summary import summarize
        >>> result = summarize(long_text, num_sentences=3)
        >>> print(result.text)
    """
    if num_sentences < 1:
        raise ValueError("num_sentences must be at least 1")

    sentences = _split_sentences(text)
    original_count = len(sentences)

    if original_count == 0:
        return SummaryResult(sentences=[], num_sentences_original=0, reduction_ratio=0.0)

    num_sentences = min(num_sentences, original_count)

    if original_count <= num_sentences:
        return SummaryResult(
            sentences=sentences,
            num_sentences_original=original_count,
            reduction_ratio=0.0,
        )

    freq = _word_freq(text)

    # Score each sentence
    def score_sentence(sentence: str) -> float:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())
        if not words:
            return 0.0
        return sum(freq.get(w, 0) for w in words) / len(words)

    scored = [(i, s, score_sentence(s)) for i, s in enumerate(sentences)]
    top = sorted(scored, key=lambda x: x[2], reverse=True)[:num_sentences]
    # Restore original order
    top_ordered = sorted(top, key=lambda x: x[0])
    selected = [s for _, s, _ in top_ordered]

    reduction = 1.0 - (num_sentences / original_count)

    return SummaryResult(
        sentences=selected,
        num_sentences_original=original_count,
        reduction_ratio=reduction,
    )
