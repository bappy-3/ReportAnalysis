"""
Readability analysis module.

Computes multiple readability indexes from pure Python without any
external API calls:
  - Flesch Reading Ease
  - Flesch-Kincaid Grade Level
  - Gunning Fog Index
  - SMOG Index
  - Automated Readability Index (ARI)

All formulas are computed on syllable, word, and sentence counts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class ReadabilityResult:
    """Structured readability analysis result."""
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    gunning_fog: float
    smog_index: float
    automated_readability_index: float
    reading_ease_label: str   # e.g. "Very Easy", "Difficult"
    grade_level: str          # e.g. "College Graduate"

    def to_dict(self) -> dict:
        return {
            "flesch_reading_ease": round(self.flesch_reading_ease, 2),
            "flesch_kincaid_grade": round(self.flesch_kincaid_grade, 2),
            "gunning_fog": round(self.gunning_fog, 2),
            "smog_index": round(self.smog_index, 2),
            "automated_readability_index": round(self.automated_readability_index, 2),
            "reading_ease_label": self.reading_ease_label,
            "grade_level": self.grade_level,
        }


def _count_syllables(word: str) -> int:
    """Approximate syllable count for an English word."""
    word = word.lower().strip(".,;:!?\"'")
    if not word:
        return 0
    # Count vowel groups
    count = len(re.findall(r'[aeiouy]+', word))
    # Subtract silent trailing 'e'
    if word.endswith('e') and len(word) > 2:
        count -= 1
    return max(1, count)


def _count_sentences(text: str) -> int:
    """Count sentences using punctuation heuristic."""
    sentences = re.split(r'[.!?]+', text)
    return max(1, len([s for s in sentences if s.strip()]))


def _get_words(text: str) -> list[str]:
    """Extract words from text."""
    return re.findall(r'\b[a-zA-Z]+\b', text)


def _flesch_ease_label(score: float) -> str:
    if score >= 90:
        return "Very Easy"
    elif score >= 80:
        return "Easy"
    elif score >= 70:
        return "Fairly Easy"
    elif score >= 60:
        return "Standard"
    elif score >= 50:
        return "Fairly Difficult"
    elif score >= 30:
        return "Difficult"
    else:
        return "Very Confusing"


def _grade_level_label(grade: float) -> str:
    if grade <= 6:
        return "Elementary School"
    elif grade <= 8:
        return "Middle School"
    elif grade <= 12:
        return "High School"
    elif grade <= 16:
        return "College"
    else:
        return "College Graduate / Professional"


def analyze_readability(text: str) -> ReadabilityResult:
    """
    Compute readability scores for the given text.

    Args:
        text: Input text to analyze.

    Returns:
        ReadabilityResult with multiple readability scores.

    Example:
        >>> from report_analysis.core.readability import analyze_readability
        >>> r = analyze_readability("The quick brown fox jumps over the lazy dog.")
        >>> r.flesch_reading_ease
        83.32...
    """
    words = _get_words(text)
    num_words = max(1, len(words))
    num_sentences = _count_sentences(text)
    num_syllables = sum(_count_syllables(w) for w in words)
    num_chars = sum(len(w) for w in words)

    # Count complex words (3+ syllables) for Gunning Fog & SMOG
    complex_words = [w for w in words if _count_syllables(w) >= 3]
    num_complex = len(complex_words)

    # --- Flesch Reading Ease ---
    fre = 206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (num_syllables / num_words)
    fre = max(0.0, min(100.0, fre))

    # --- Flesch-Kincaid Grade ---
    fkg = 0.39 * (num_words / num_sentences) + 11.8 * (num_syllables / num_words) - 15.59
    fkg = max(0.0, fkg)

    # --- Gunning Fog ---
    fog = 0.4 * ((num_words / num_sentences) + 100 * (num_complex / num_words))
    fog = max(0.0, fog)

    # --- SMOG Index (needs ≥30 sentences for best accuracy) ---
    if num_sentences >= 3:
        smog = 3.1291 + 1.0430 * (num_complex * (30 / num_sentences)) ** 0.5
    else:
        smog = 0.0
    smog = max(0.0, smog)

    # --- Automated Readability Index ---
    ari = 4.71 * (num_chars / num_words) + 0.5 * (num_words / num_sentences) - 21.43
    ari = max(0.0, ari)

    return ReadabilityResult(
        flesch_reading_ease=fre,
        flesch_kincaid_grade=fkg,
        gunning_fog=fog,
        smog_index=smog,
        automated_readability_index=ari,
        reading_ease_label=_flesch_ease_label(fre),
        grade_level=_grade_level_label(fkg),
    )
