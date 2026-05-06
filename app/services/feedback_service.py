"""
feedback_service.py
-------------------
Generates actionable feedback and improvement suggestions
based on parsed resume data, missing keywords, and ATS score.
"""

import logging

from app.models.schemas import ParsedResume

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Bullet point quality analysis
# ---------------------------------------------------------------------------

WEAK_BULLET_STARTERS = {
    "responsible for", "helped", "assisted", "worked on",
    "participated in", "involved in", "tasked with", "did",
}

STRONG_ACTION_VERBS = {
    "achieved", "built", "created", "delivered", "designed", "developed",
    "engineered", "improved", "implemented", "increased", "launched",
    "led", "managed", "optimized", "reduced", "scaled", "streamlined",
    "architected", "automated", "drove", "established", "generated",
    "mentored", "migrated", "orchestrated", "pioneered", "resolved",
    "revamped", "spearheaded", "transformed",
}


def _analyze_bullet_points(experience: list[str]) -> list[str]:
    """Identify weak bullet points and suggest improvements."""
    suggestions: list[str] = []
    weak_count = 0

    for line in experience:
        line_lower = line.lower().strip()
        for weak in WEAK_BULLET_STARTERS:
            if line_lower.startswith(weak):
                weak_count += 1
                break

    if weak_count > 0:
        suggestions.append(
            f"Found {weak_count} weak bullet point(s) starting with passive phrases "
            f"like 'Responsible for...' — replace with strong action verbs: "
            f"Built, Designed, Implemented, Optimized, Led."
        )

    # Check for quantifiable results
    has_numbers = sum(1 for line in experience if any(c.isdigit() for c in line))
    if experience and has_numbers < len(experience) * 0.3:
        suggestions.append(
            "Less than 30% of your bullet points contain quantifiable metrics. "
            "Add numbers: revenue impact, % improvements, team size, users served."
        )

    return suggestions


# ---------------------------------------------------------------------------
# Section-based feedback
# ---------------------------------------------------------------------------


def _section_feedback(parsed: ParsedResume) -> list[str]:
    """Generate feedback based on section completeness and quality."""
    suggestions: list[str] = []

    if not parsed.skills:
        suggestions.append(
            "⚠️ No skills section detected. Add a clear 'Skills' or "
            "'Technical Skills' section with relevant technologies."
        )
    elif len(parsed.skills) < 5:
        suggestions.append(
            "Your skills section is thin. Aim for 8-15 relevant skills "
            "that match the job description."
        )

    if not parsed.experience:
        suggestions.append(
            "⚠️ No experience section detected. Ensure your resume has a clearly "
            "labelled 'Experience' or 'Work Experience' section."
        )
    elif len(parsed.experience) < 4:
        suggestions.append(
            "Your experience section has few entries. Expand with more "
            "bullet points highlighting impact and achievements."
        )

    if not parsed.education:
        suggestions.append(
            "⚠️ No education section detected. Include your degree, "
            "institution, and graduation year."
        )

    if not parsed.projects:
        suggestions.append(
            "Consider adding a 'Projects' section to showcase hands-on work, "
            "especially if you have less than 3 years of experience."
        )

    return suggestions


# ---------------------------------------------------------------------------
# Keyword-based feedback
# ---------------------------------------------------------------------------


def _keyword_feedback(missing_keywords: list[str]) -> list[str]:
    """Generate suggestions based on missing keywords."""
    suggestions: list[str] = []

    if not missing_keywords:
        suggestions.append(
            "✅ Great keyword coverage! Your resume matches the job description well."
        )
        return suggestions

    if len(missing_keywords) > 10:
        suggestions.append(
            f"Your resume is missing {len(missing_keywords)} keywords from the job "
            f"description. This significantly hurts ATS ranking. Focus on the top ones."
        )

    # Group top missing keywords
    top_missing = missing_keywords[:10]
    suggestions.append(
        f"Add these missing keywords naturally into your resume: "
        f"{', '.join(top_missing)}"
    )

    return suggestions


# ---------------------------------------------------------------------------
# ATS-based feedback
# ---------------------------------------------------------------------------


def _ats_feedback(ats_score: float) -> list[str]:
    """Generate feedback based on ATS score."""
    suggestions: list[str] = []

    if ats_score < 50:
        suggestions.append(
            "Your ATS compatibility is low. Ensure: clear section headers, "
            "no tables/graphics, standard fonts, and single-column layout."
        )
    elif ats_score < 70:
        suggestions.append(
            "ATS compatibility is moderate. Check for consistent formatting, "
            "avoid headers/footers with critical info, use standard date formats."
        )

    return suggestions


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def generate_feedback(
    parsed: ParsedResume,
    missing_keywords: list[str],
    ats_score: float,
) -> list[str]:
    """
    Generate comprehensive improvement suggestions.

    Combines:
    - Bullet point quality analysis
    - Section completeness feedback
    - Missing keyword suggestions
    - ATS compatibility tips
    """
    suggestions: list[str] = []

    suggestions.extend(_section_feedback(parsed))
    suggestions.extend(_analyze_bullet_points(parsed.experience))
    suggestions.extend(_keyword_feedback(missing_keywords))
    suggestions.extend(_ats_feedback(ats_score))

    logger.info("Generated %d feedback suggestions", len(suggestions))

    return suggestions
