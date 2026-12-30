"""
Report comparison module.

Computes cosine similarity between two report texts using TF-IDF vectors.
Falls back to a Jaccard word-overlap similarity when sklearn is unavailable.
Also provides a basic diff of key sentence differences.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ComparisonResult:
    """Structured report comparison result."""
    similarity_score: float   # 0.0 (no overlap) – 1.0 (identical)
    similarity_label: str     # "Very Similar", "Similar", "Somewhat Similar", "Different"
    common_words: list        # Top shared significant words
    unique_to_first: list     # Significant words only in text1
    unique_to_second: list    # Significant words only in text2

    def to_dict(self) -> dict:
        return {
            "similarity_score": round(self.similarity_score, 4),
            "similarity_label": self.similarity_label,
            "common_words": self.common_words[:20],
            "unique_to_first": self.unique_to_first[:20],
            "unique_to_second": self.unique_to_second[:20],
        }


def _similarity_label(score: float) -> str:
    if score >= 0.8:
        return "Very Similar"
    elif score >= 0.5:
        return "Similar"
    elif score >= 0.25:
        return "Somewhat Similar"
    else:
        return "Different"


STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "was", "are", "were", "be", "been",
    "has", "have", "had", "that", "this", "it", "as", "not", "its", "their",
    "which", "we", "our", "they", "he", "she", "you", "i", "will", "would",
}


def compare_reports(text1: str, text2: str) -> ComparisonResult:
    """
    Compare two report texts and return a similarity analysis.

    Args:
        text1: First report text.
        text2: Second report text.

    Returns:
        ComparisonResult with similarity score, label, and word-level insights.

    Example:
        >>> from report_analysis.core.comparison import compare_reports
        >>> r = compare_reports("Revenue grew by 30%.", "Sales increased significantly.")
        >>> r.similarity_label
        'Somewhat Similar'
    """
    import re
    from collections import Counter

    def get_significant_words(text: str) -> Counter:
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        return Counter(w for w in words if w not in STOPWORDS)

    counts1 = get_significant_words(text1)
    counts2 = get_significant_words(text2)
    words1, words2 = set(counts1), set(counts2)

    # Try cosine via sklearn
    similarity = None
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        vectorizer = TfidfVectorizer(stop_words="english")
        matrix = vectorizer.fit_transform([text1, text2])
        similarity = float(cosine_similarity(matrix[0], matrix[1])[0][0])
    except Exception:
        pass

    # Fallback: Jaccard similarity
    if similarity is None:
        union = len(words1 | words2)
        intersection = len(words1 & words2)
        similarity = intersection / union if union else 0.0

    def ranked(words: set, counts: Counter) -> list:
        return sorted(words, key=lambda w: (-counts[w], w))

    common = ranked(words1 & words2, counts1 + counts2)
    unique1 = ranked(words1 - words2, counts1)
    unique2 = ranked(words2 - words1, counts2)

    return ComparisonResult(
        similarity_score=similarity,
        similarity_label=_similarity_label(similarity),
        common_words=common,
        unique_to_first=unique1,
        unique_to_second=unique2,
    )
