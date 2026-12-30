"""Sentence splitting shared by the statistics, readability and summary modules."""

from __future__ import annotations

import re
from typing import List

# A sentence ends at . ! or ? (plus any closing quote or bracket) followed by whitespace.
_BOUNDARY = re.compile(r"""(?:(?<=[.!?])|(?<=[.!?]["')\]]))\s+""")

# Abbreviations that are normally followed by more of the same sentence.
_NEVER_END = re.compile(r"\b(?:mr|mrs|ms|dr|prof|st|vs|fig|approx|e\.g|i\.e)\.$", re.IGNORECASE)

# Abbreviations that can also end a sentence: join only if what follows cannot start one.
_MAY_END = re.compile(r"\b(?:inc|ltd|co|corp|jr|sr|etc|no|u\.s|u\.k)\.$", re.IGNORECASE)


def split_sentences(text: str) -> List[str]:
    """Split text into sentences without breaking decimals or common abbreviations."""
    sentences: List[str] = []
    for part in _BOUNDARY.split(text.strip()):
        if not part:
            continue
        if sentences:
            previous = sentences[-1]
            continues = part[0].islower() or part[0].isdigit()
            if _NEVER_END.search(previous) or (continues and _MAY_END.search(previous)):
                sentences[-1] = f"{previous} {part}"
                continue
        sentences.append(part)
    return sentences
