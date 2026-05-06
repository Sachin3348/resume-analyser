"""
scoring_service_v2.py
---------------------
Enhanced scoring engine with experience and skill coverage scores.

Formula:
    final = 0.25 * keyword + 0.25 * semantic + 0.20 * ats
          + 0.15 * experience + 0.15 * skill_coverage
"""

import logging
import re

from app.models.schemas import ParsedResume

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Weights (must sum to 1.0)
# ---------------------------------------------------------------------------
WEIGHTS = {
    "keyword": 0.25,
    "semantic": 0.25,
    "ats": 0.20,
    "experience": 0.15,
    "skill_coverage": 0.15,
}


# ---------------------------------------------------------------------------
# Experience scoring
# ---------------------------------------------------------------------------

# Patterns to detect years of experience
YEAR_PATTERNS = [
    re.compile(r"(\d{4})\s*[-–—]\s*(\d{4}|present|current|now)", re.IGNORECASE),
    re.compile(r"(\d+)\+?\s*years?\s*(of)?\s*experience", re.IGNORECASE),
]


def compute_experience_score(parsed: ParsedResume) -> float:
    """
    Score 0-100 based on experience quality and quantity.

    Evaluates:
    - Number of roles/entries
    - Duration indicators (years)
    - Bullet point depth per role
    - Action verb usage
    """
    experience = parsed.experience
    if not experience:
        return 10.0  # Minimal score for no experience

    score = 0.0

    # --- Factor 1: Number of experience entries (max 30 pts) ---
    entry_count = len(experience)
    if entry_count >= 8:
        score += 30
    elif entry_count >= 5:
        score += 25
    elif entry_count >= 3:
        score += 20
    else:
        score += entry_count * 7

    # --- Factor 2: Year/duration indicators (max 25 pts) ---
    full_text = "\n".join(experience)
    year_matches = 0
    for pattern in YEAR_PATTERNS:
        year_matches += len(pattern.findall(full_text))

    if year_matches >= 3:
        score += 25
    elif year_matches >= 1:
        score += 15
    else:
        score += 5  # no dates found is a weak signal

    # --- Factor 3: Quantifiable metrics (max 25 pts) ---
    lines_with_numbers = sum(
        1 for line in experience
        if re.search(r"\d+[%$kKmM]|\d+\s*(users|clients|projects|team)", line)
    )
    metric_ratio = lines_with_numbers / max(len(experience), 1)
    score += min(25, metric_ratio * 50)

    # --- Factor 4: Action verbs (max 20 pts) ---
    ACTION_VERBS = {
        "built", "designed", "developed", "implemented", "led", "managed",
        "created", "launched", "improved", "reduced", "increased", "delivered",
        "automated", "optimized", "architected", "scaled", "mentored",
        "migrated", "established", "drove", "resolved", "orchestrated",
    }
    text_lower = full_text.lower()
    verbs_found = sum(1 for v in ACTION_VERBS if v in text_lower)
    score += min(20, verbs_found * 3)

    return round(min(100.0, score), 2)


# ---------------------------------------------------------------------------
# Skill coverage scoring
# ---------------------------------------------------------------------------


def compute_skill_coverage_score(
    parsed: ParsedResume,
    job_keywords: list[str],
) -> float:
    """
    Score 0-100 based on how well the resume's skills cover the JD requirements.

    Different from keyword_score:
    - Focuses specifically on the skills section
    - Rewards breadth and depth of skill listing
    - Penalizes skill gaps in critical areas
    """
    resume_skills = set(s.lower() for s in parsed.skills)
    if not job_keywords:
        return 50.0  # neutral if no JD keywords

    # Extract JD keywords that look like skills (short, technical)
    jd_skills = set(
        kw for kw in job_keywords
        if len(kw.split()) <= 3 and len(kw) < 30
    )

    if not jd_skills:
        return 50.0

    # --- Factor 1: Direct skill match (max 60 pts) ---
    matched = 0
    for jd_skill in jd_skills:
        # Check if any resume skill contains or matches the JD skill
        if any(jd_skill in rs or rs in jd_skill for rs in resume_skills):
            matched += 1

    match_ratio = matched / len(jd_skills)
    score = match_ratio * 60

    # --- Factor 2: Resume skill breadth (max 20 pts) ---
    if len(resume_skills) >= 15:
        score += 20
    elif len(resume_skills) >= 10:
        score += 15
    elif len(resume_skills) >= 5:
        score += 10
    else:
        score += len(resume_skills) * 2

    # --- Factor 3: Skills mentioned in experience (max 20 pts) ---
    exp_text = " ".join(parsed.experience).lower()
    skills_in_exp = sum(1 for s in resume_skills if s in exp_text)
    exp_ratio = skills_in_exp / max(len(resume_skills), 1)
    score += exp_ratio * 20

    return round(min(100.0, score), 2)


# ---------------------------------------------------------------------------
# Final score combinator
# ---------------------------------------------------------------------------


def compute_final_score_v2(
    keyword_score: float,
    semantic_score: float,
    ats_score: float,
    experience_score: float,
    skill_coverage_score: float,
) -> float:
    """
    Compute weighted final score using V2 formula.

    All inputs: 0-100 range.
    Output: 0-100 range.
    """
    # Clamp all inputs
    scores = {
        "keyword": max(0.0, min(100.0, keyword_score)),
        "semantic": max(0.0, min(100.0, semantic_score)),
        "ats": max(0.0, min(100.0, ats_score)),
        "experience": max(0.0, min(100.0, experience_score)),
        "skill_coverage": max(0.0, min(100.0, skill_coverage_score)),
    }

    final = sum(scores[key] * WEIGHTS[key] for key in WEIGHTS)

    logger.info(
        "Final score V2: %.1f | kw=%.1f sem=%.1f ats=%.1f exp=%.1f skl=%.1f",
        final, scores["keyword"], scores["semantic"],
        scores["ats"], scores["experience"], scores["skill_coverage"],
    )

    return round(final, 2)
