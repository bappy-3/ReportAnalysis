"""
Language detection module.

Thin wrapper around langdetect (which uses Google's language detection library).
Falls back to a basic heuristic if langdetect is not installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

# ISO 639-1 → human readable name mapping (common languages)
LANGUAGE_NAMES = {
    "af": "Afrikaans", "ar": "Arabic", "bg": "Bulgarian", "bn": "Bengali",
    "ca": "Catalan", "cs": "Czech", "cy": "Welsh", "da": "Danish",
    "de": "German", "el": "Greek", "en": "English", "es": "Spanish",
    "et": "Estonian", "fa": "Persian", "fi": "Finnish", "fr": "French",
    "gu": "Gujarati", "he": "Hebrew", "hi": "Hindi", "hr": "Croatian",
    "hu": "Hungarian", "id": "Indonesian", "it": "Italian", "ja": "Japanese",
    "kn": "Kannada", "ko": "Korean", "lt": "Lithuanian", "lv": "Latvian",
    "mk": "Macedonian", "ml": "Malayalam", "mr": "Marathi", "ne": "Nepali",
    "nl": "Dutch", "no": "Norwegian", "pa": "Punjabi", "pl": "Polish",
    "pt": "Portuguese", "ro": "Romanian", "ru": "Russian", "sk": "Slovak",
    "sl": "Slovenian", "so": "Somali", "sq": "Albanian", "sv": "Swedish",
    "sw": "Swahili", "ta": "Tamil", "te": "Telugu", "th": "Thai",
    "tl": "Filipino", "tr": "Turkish", "uk": "Ukrainian", "ur": "Urdu",
    "vi": "Vietnamese", "zh-cn": "Chinese (Simplified)", "zh-tw": "Chinese (Traditional)",
}


@dataclass
class LanguageResult:
    """Structured language detection result."""
    code: str           # ISO 639-1 code (e.g. "en")
    name: str           # Human-readable name (e.g. "English")
    confidence: Optional[float] = None   # 0.0–1.0 if available

    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "name": self.name,
            "confidence": round(self.confidence, 4) if self.confidence is not None else None,
        }


def detect_language(text: str) -> LanguageResult:
    """
    Detect the language of the input text.

    Args:
        text: Input text.

    Returns:
        LanguageResult with ISO code, human-readable name and confidence.

    Example:
        >>> from report_analysis.core.language import detect_language
        >>> result = detect_language("The quarterly financial results showed a profit.")
        >>> result.name
        'English'
    """
    if not text or len(text.strip()) < 10:
        return LanguageResult(code="unknown", name="Unknown")

    try:
        from langdetect import DetectorFactory, detect, detect_langs

        DetectorFactory.seed = 0  # same text, same answer
        code = detect(text)
        # Get probabilities
        probs = detect_langs(text)
        confidence = None
        for item in probs:
            if item.lang == code:
                confidence = item.prob
                break
        name = LANGUAGE_NAMES.get(code.lower(), code.upper())
        return LanguageResult(code=code, name=name, confidence=confidence)
    except ImportError:
        # Fallback: simple English heuristic
        common_en = {"the", "is", "are", "was", "were", "and", "of", "to", "in", "a"}
        words = set(text.lower().split())
        if len(words & common_en) >= 3:
            return LanguageResult(code="en", name="English (estimated)", confidence=None)
        return LanguageResult(code="unknown", name="Unknown (langdetect not installed)", confidence=None)
    except Exception:
        return LanguageResult(code="unknown", name="Unknown")
