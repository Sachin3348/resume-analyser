"""
scoring_service.py
------------------
Combines keyword, semantic, and ATS scores into a final weighted score.
"""

import logging

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Score weights (must sum to 1.0)
# ---------------------------------------------------------------------------
WEIGHT_KEYWORD = 0.40
WEIGHT_SEMANTIC = 0.40
WEIGHT_ATS = 0.20


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def compute_final_score(
    keyword_score: float,
    semantic_score: float,
    ats_score: float,
) -> float:
    """
    Compute the final resume-job match score.

    Formula:
        final = 0.4 * keyword + 0.4 * semantic + 0.2 * ats

    All inputs should be in range [0, 100].
    Returns a score in range [0, 100].
    """
    # Clamp inputs
    keyword_score = max(0.0, min(100.0, keyword_score))
    semantic_score = max(0.0, min(100.0, semantic_score))
    ats_score = max(0.0, min(100.0, ats_score))

    final = (
        WEIGHT_KEYWORD * keyword_score
        + WEIGHT_SEMANTIC * semantic_score
        + WEIGHT_ATS * ats_score
    )

    logger.info(
        "Final score: %.1f (keyword=%.1f, semantic=%.1f, ats=%.1f)",
        final, keyword_score, semantic_score, ats_score,
    )

    return round(final, 2)
