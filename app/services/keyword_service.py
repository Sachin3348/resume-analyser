"""
keyword_service.py
------------------
Extracts keywords from a job description and computes
keyword overlap score against a parsed resume.
"""

import logging
import re
from collections import Counter

import spacy

from app.config import settings
from app.models.schemas import ParsedResume
from app.utils.text import tokenize

logger = logging.getLogger(__name__)

_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load(settings.spacy_model)
    return _nlp


# ---------------------------------------------------------------------------
# Stopwords to exclude from keyword extraction
# ---------------------------------------------------------------------------
STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "must",
    "that", "this", "these", "those", "it", "its", "we", "our", "you",
    "your", "they", "their", "he", "she", "his", "her", "i", "my", "me",
    "as", "if", "not", "no", "so", "up", "out", "about", "into", "over",
    "after", "before", "between", "under", "again", "then", "once", "all",
    "also", "very", "just", "more", "most", "other", "some", "such", "than",
    "too", "only", "same", "etc", "e.g", "i.e", "ability", "experience",
    "work", "working", "team", "role", "position", "job", "company",
    "responsible", "responsibilities", "required", "requirements", "strong",
    "excellent", "good", "well", "including", "using", "used", "use",
}


# ---------------------------------------------------------------------------
# Keyword extraction from job description
# ---------------------------------------------------------------------------


def extract_keywords(job_description: str) -> list[str]:
    """
    Extract meaningful keywords/phrases from a job description.
    Uses spaCy noun chunks + single-token filtering.
    Returns deduplicated lowercase keywords sorted by frequency.
    """
    nlp = _get_nlp()
    doc = nlp(job_description)

    keywords: Counter[str] = Counter()

    # 1. Noun chunks (multi-word phrases like "machine learning")
    for chunk in doc.noun_chunks:
        phrase = chunk.text.strip().lower()
        # Filter out stopword-only chunks
        words = phrase.split()
        meaningful = [w for w in words if w not in STOPWORDS]
        if meaningful and len(phrase) < 50:
            cleaned = " ".join(meaningful)
            if len(cleaned) > 2:
                keywords[cleaned] += 1

    # 2. Named entities (ORG, PRODUCT, SKILL-like)
    for ent in doc.ents:
        if ent.label_ in ("ORG", "PRODUCT", "GPE", "WORK_OF_ART"):
            keywords[ent.text.strip().lower()] += 1

    # 3. Single important tokens (nouns, proper nouns)
    for token in doc:
        if (
            token.pos_ in ("NOUN", "PROPN")
            and token.text.lower() not in STOPWORDS
            and len(token.text) > 2
            and token.is_alpha
        ):
            keywords[token.text.lower()] += 1

    # Return keywords sorted by frequency (most common first)
    sorted_keywords = [kw for kw, _ in keywords.most_common(80)]
    return sorted_keywords


# ---------------------------------------------------------------------------
# Keyword match scoring
# ---------------------------------------------------------------------------


def compute_keyword_score(
    parsed_resume: ParsedResume, job_keywords: list[str]
) -> tuple[float, list[str]]:
    """
    Compute percentage of job keywords found in the resume.

    Returns:
        (score 0-100, list of missing keywords)
    """
    if not job_keywords:
        return 0.0, []

    resume_text_lower = parsed_resume.raw_text.lower()
    resume_tokens = set(tokenize(parsed_resume.raw_text))

    matched = 0
    missing: list[str] = []

    for keyword in job_keywords:
        # Check exact substring match or token match
        if keyword in resume_text_lower:
            matched += 1
        elif set(keyword.split()).intersection(resume_tokens):
            matched += 0.5  # partial credit for partial match
        else:
            missing.append(keyword)

    score = (matched / len(job_keywords)) * 100
    score = min(score, 100.0)

    logger.info(
        "Keyword score: %.1f%% (%d/%d matched, %d missing)",
        score, int(matched), len(job_keywords), len(missing),
    )

    return round(score, 2), missing[:20]  # cap missing list at 20
