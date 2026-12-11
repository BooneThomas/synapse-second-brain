"""Tokenizer — the single source of truth, mirrored in site/js/text.js."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path


def load_stopwords(path: str = "configs/stopwords.txt") -> set[str]:
    """Load stop words from a file."""
    p = Path(path)
    if not p.exists():
        return set()
    return {
        line.strip().lower()
        for line in p.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }


def tokenize(text: str, stopwords: set[str] | None = None) -> list[str]:
    """Tokenize text using the Synapse rules.

    1. Unicode NFKD; remove combining marks.
    2. Lowercase.
    3. Tokens = maximal runs of [a-z0-9].
    4. Drop tokens shorter than 2 characters, tokens that are only digits,
       and stop words.
    """
    if stopwords is None:
        stopwords = set()

    # NFKD normalization, remove combining marks
    nfkd = unicodedata.normalize("NFKD", text)
    no_marks = "".join(c for c in nfkd if not unicodedata.combining(c))

    # Lowercase
    lower = no_marks.lower()

    # Extract tokens: maximal runs of [a-z0-9]
    raw_tokens = re.findall(r"[a-z0-9]+", lower)

    # Filter
    result = []
    for t in raw_tokens:
        if len(t) < 2:
            continue
        if t.isdigit():
            continue
        if t in stopwords:
            continue
        result.append(t)

    return result
