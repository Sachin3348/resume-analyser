"""
ats_service.py
--------------
Evaluates resume against ATS (Applicant Tracking System) heuristics:
- Section completeness
- Keyword density
- Formatting quality indicators
"""

import logging
import re

from app.models.schemas import ParsedResume

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Heuristic weights (sum to 1.0)
# ---------------------------------------------------------------------------
WEIGHTS = {
    "section_completeness": 0.35,
    "keyword_density": 0.25,
    "formatting": 0.20,
    "length": 0.20,
}


# ---------------------------------------------------------------------------
# Individual heuristic evaluators
# ---------------------------------------------------------------------------


def _score_section_completeness(parsed: ParsedResume) -> float:
    """Score 0-100 based on presence and quality of key sections."""
    score = 0.0
    max_score = 100.0

    # Required sections (25 pts each)
    if parsed.skills:
        score += 25
    if parsed.experience:
        score += 25
    if parsed.education:
        score += 25

    # Bonus sections
    if parsed.projects:
        score += 15

    # Quality: experience should have multiple entries
    if len(parsed.experience) >= 3:
        score += 5
    if len(parsed.skills) >= 5:
        score += 5

    return min(score, max_score)


def _score_keyword_density(parsed: ParsedResume) -> float:
    """
    Score 0-100 based on keyword density in the resume.
    Good resumes have a healthy ratio of meaningful terms.
    """
    text = parsed.raw_text
    words = re.findall(r"[a-z]+", text.lower())
    total_words = len(words)

    if total_words == 0:
        return 0.0

    # Count unique meaningful words (>3 chars)
    meaningful = set(w for w in words if len(w) > 3)
    unique_ratio = len(meaningful) / total_words

    # Ideal range: 0.3-0.6 unique meaningful word ratio
    if 0.3 <= unique_ratio <= 0.6:
        score = 100.0
    elif unique_ratio < 0.3:
        score = (unique_ratio / 0.3) * 100
    else:
        score = max(60.0, 100 - (unique_ratio - 0.6) * 200)

    return round(score, 2)


def _score_formatting(parsed: ParsedResume) -> float:
    """
    Score 0-100 based on formatting heuristics:
    - Bullet points usage
    - Consistent line lengths
    - No excessive special characters
    """
    text = parsed.raw_text
    lines = [l for l in text.split("\n") if l.strip()]
    score = 100.0

    if not lines:
        return 0.0

    # Penalize: no bullet points in experience (suggests bad formatting)
    exp_text = "\n".join(parsed.experience)
    bullet_patterns = re.findall(r"[•\-\*▪►]", exp_text)
    if parsed.experience and not bullet_patterns:
        score -= 15

    # Penalize: lines that are too long (ATS may truncate)
    long_lines = sum(1 for l in lines if len(l) > 120)
    if long_lines > len(lines) * 0.3:
        score -= 15

    # Penalize: excessive special characters (tables, graphics markers)
    special_char_ratio = len(re.findall(r"[^\w\s.,;:\-•()/]", text)) / max(len(text), 1)
    if special_char_ratio > 0.05:
        score -= 20

    # Penalize: too few lines (thin resume)
    if len(lines) < 15:
        score -= 10

    return max(0.0, round(score, 2))


def _score_length(parsed: ParsedResume) -> float:
    """
    Score 0-100 based on resume length.
    Ideal: 400-1200 words.
    """
    words = parsed.raw_text.split()
    word_count = len(words)

    if word_count < 100:
        return 20.0
    elif word_count < 300:
        return 50.0
    elif 400 <= word_count <= 1200:
        return 100.0
    elif word_count <= 1800:
        return 80.0
    else:
        return 60.0  # too long


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def compute_ats_score(parsed: ParsedResume) -> float:
    """
    Compute overall ATS compatibility score (0-100).
    Combines multiple heuristic sub-scores with defined weights.
    """
    sub_scores = {
        "section_completeness": _score_section_completeness(parsed),
        "keyword_density": _score_keyword_density(parsed),
        "formatting": _score_formatting(parsed),
        "length": _score_length(parsed),
    }

    weighted_score = sum(
        sub_scores[key] * WEIGHTS[key] for key in WEIGHTS
    )

    logger.info("ATS sub-scores: %s → total: %.1f", sub_scores, weighted_score)

    return round(weighted_score, 2)
