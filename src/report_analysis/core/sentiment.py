"""
Sentiment analysis module.

Uses mean per-sentence VADER scores for the label and confidence.
Optional TextBlob polarity and subjectivity are reported separately.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean
from typing import Optional

from report_analysis.core.sentences import split_sentences


def _ensure_vader():
    """Download VADER lexicon if not already present."""
    import nltk
    try:
        nltk.data.find("sentiment/vader_lexicon.zip")
    except LookupError:
        nltk.download("vader_lexicon", quiet=True)


@dataclass
class SentimentResult:
    """Structured sentiment analysis result."""
    label: str           # "positive", "negative", "neutral"
    compound: float      # -1.0 to 1.0
    positive: float      # 0.0 to 1.0
    negative: float      # 0.0 to 1.0
    neutral: float       # 0.0 to 1.0
    textblob_polarity: Optional[float] = None    # -1.0 to 1.0
    textblob_subjectivity: Optional[float] = None  # 0.0 to 1.0
    confidence: Optional[str] = None  # "high", "medium", "low"

    def to_dict(self) -> dict:
        return {
            "label": self.label,
            "compound": round(self.compound, 4),
            "positive": round(self.positive, 4),
            "negative": round(self.negative, 4),
            "neutral": round(self.neutral, 4),
            "textblob_polarity": round(self.textblob_polarity, 4) if self.textblob_polarity is not None else None,
            "textblob_subjectivity": round(self.textblob_subjectivity, 4) if self.textblob_subjectivity is not None else None,
            "confidence": self.confidence,
        }


def analyze_sentiment(text: str) -> SentimentResult:
    """
    Analyze text using equally weighted per-sentence VADER scores.

    Averaging sentences avoids saturating the compound score as a report grows.
    Label and confidence thresholds apply to the mean compound score; TextBlob
    remains an independent, optional whole-document signal.

    Args:
        text: The input text to analyze.

    Returns:
        SentimentResult with label, scores and confidence.

    Example:
        >>> from report_analysis.core.sentiment import analyze_sentiment
        >>> result = analyze_sentiment("The report exceeded all expectations!")
        >>> result.label
        'positive'
    """
    if not text or not text.strip():
        return SentimentResult(
            label="neutral", compound=0.0, positive=0.0,
            negative=0.0, neutral=1.0, confidence="low"
        )

    _ensure_vader()
    from nltk.sentiment import SentimentIntensityAnalyzer

    sia = SentimentIntensityAnalyzer()
    sentence_scores = [sia.polarity_scores(sentence) for sentence in split_sentences(text)]
    scores = {
        key: fmean(score[key] for score in sentence_scores)
        for key in ("compound", "pos", "neg", "neu")
    }

    compound = scores["compound"]
    pos = scores["pos"]
    neg = scores["neg"]
    neu = scores["neu"]

    # VADER label
    if compound >= 0.05:
        vader_label = "positive"
    elif compound <= -0.05:
        vader_label = "negative"
    else:
        vader_label = "neutral"

    # Confidence based on compound magnitude
    abs_compound = abs(compound)
    if abs_compound >= 0.5:
        confidence = "high"
    elif abs_compound >= 0.2:
        confidence = "medium"
    else:
        confidence = "low"

    # TextBlob secondary signal
    tb_polarity = None
    tb_subjectivity = None
    try:
        from textblob import TextBlob
        blob = TextBlob(text)
        tb_polarity = blob.sentiment.polarity
        tb_subjectivity = blob.sentiment.subjectivity
    except ImportError:
        pass

    return SentimentResult(
        label=vader_label,
        compound=compound,
        positive=pos,
        negative=neg,
        neutral=neu,
        textblob_polarity=tb_polarity,
        textblob_subjectivity=tb_subjectivity,
        confidence=confidence,
    )
