"""
Text statistics module.

Computes rich quantitative statistics about a piece of text:
  - Word count, unique words, vocabulary richness
  - Sentence count, paragraph count
  - Character count (with/without spaces)
  - Average word length, average sentence length
  - Estimated reading time
  - Lexical diversity
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from report_analysis.core.sentences import split_sentences


@dataclass
class StatsResult:
    """Structured text statistics result."""
    char_count: int
    char_count_no_spaces: int
    word_count: int
    unique_word_count: int
    sentence_count: int
    paragraph_count: int
    avg_word_length: float
    avg_sentence_length: float   # words per sentence
    vocabulary_richness: float   # unique / total words (0–1)
    reading_time_seconds: int    # at 200 wpm
    reading_time_label: str      # e.g. "2 min 30 sec"

    def to_dict(self) -> dict:
        return {
            "char_count": self.char_count,
            "char_count_no_spaces": self.char_count_no_spaces,
            "word_count": self.word_count,
            "unique_word_count": self.unique_word_count,
            "sentence_count": self.sentence_count,
            "paragraph_count": self.paragraph_count,
            "avg_word_length": round(self.avg_word_length, 2),
            "avg_sentence_length": round(self.avg_sentence_length, 2),
            "vocabulary_richness": round(self.vocabulary_richness, 4),
            "reading_time_seconds": self.reading_time_seconds,
            "reading_time_label": self.reading_time_label,
        }


def _format_time(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds} sec"
    minutes = seconds // 60
    secs = seconds % 60
    if secs == 0:
        return f"{minutes} min"
    return f"{minutes} min {secs} sec"


def compute_stats(text: str) -> StatsResult:
    """
    Compute detailed text statistics.

    Args:
        text: Input text.

    Returns:
        StatsResult with quantitative text metrics.

    Example:
        >>> from report_analysis.core.stats import compute_stats
        >>> s = compute_stats("Hello world. This is a test.")
        >>> s.word_count
        6
    """
    if not text or not text.strip():
        return StatsResult(
            char_count=0, char_count_no_spaces=0, word_count=0,
            unique_word_count=0, sentence_count=0, paragraph_count=0,
            avg_word_length=0.0, avg_sentence_length=0.0,
            vocabulary_richness=0.0, reading_time_seconds=0,
            reading_time_label="0 sec",
        )

    char_count = len(text)
    char_no_spaces = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))

    # Letters from any alphabet, keeping contractions such as "don't" whole
    words = re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*", text)
    word_count = len(words)
    unique_words = set(w.lower() for w in words)
    unique_word_count = len(unique_words)

    sentence_count = max(1, len(split_sentences(text)))

    paragraphs = [p for p in text.split('\n\n') if p.strip()]
    paragraph_count = max(1, len(paragraphs))

    avg_word_len = sum(len(w) for w in words) / word_count if word_count else 0.0
    avg_sent_len = word_count / sentence_count

    vocab_richness = unique_word_count / word_count if word_count else 0.0

    # 200 words per minute reading speed
    reading_secs = max(1, int((word_count / 200) * 60))
    reading_label = _format_time(reading_secs)

    return StatsResult(
        char_count=char_count,
        char_count_no_spaces=char_no_spaces,
        word_count=word_count,
        unique_word_count=unique_word_count,
        sentence_count=sentence_count,
        paragraph_count=paragraph_count,
        avg_word_length=avg_word_len,
        avg_sentence_length=avg_sent_len,
        vocabulary_richness=vocab_richness,
        reading_time_seconds=reading_secs,
        reading_time_label=reading_label,
    )
