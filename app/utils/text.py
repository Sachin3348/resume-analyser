"""Shared text utility functions."""

import re


def clean_text(text: str) -> str:
    """Normalize whitespace and strip control characters."""
    text = re.sub(r"[^\S\n]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize(text: str) -> list[str]:
    """Simple whitespace + punctuation tokenizer returning lowercase tokens."""
    return re.findall(r"[a-z0-9#+.\-]+", text.lower())
