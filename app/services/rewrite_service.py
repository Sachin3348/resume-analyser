"""
rewrite_service.py
------------------
Rewrites resume bullet points with stronger action verbs,
quantifiable metrics, and better alignment to job descriptions.

Provides rule-based rewriting with an interface ready for LLM integration.
"""

import logging
import re
import random

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Action verb mappings (weak → strong alternatives)
# ---------------------------------------------------------------------------
VERB_UPGRADES: dict[str, list[str]] = {
    "responsible for": ["Led", "Managed", "Directed", "Oversaw"],
    "helped": ["Collaborated on", "Contributed to", "Supported"],
    "worked on": ["Developed", "Built", "Engineered", "Delivered"],
    "assisted": ["Supported", "Facilitated", "Enabled"],
    "participated in": ["Contributed to", "Drove", "Played a key role in"],
    "involved in": ["Spearheaded", "Drove", "Executed"],
    "tasked with": ["Owned", "Led", "Executed"],
    "did": ["Executed", "Delivered", "Accomplished"],
    "made": ["Created", "Developed", "Engineered"],
    "used": ["Leveraged", "Utilized", "Applied"],
    "handled": ["Managed", "Orchestrated", "Oversaw"],
    "got": ["Achieved", "Secured", "Attained"],
    "worked with": ["Partnered with", "Collaborated with"],
    "in charge of": ["Led", "Directed", "Managed"],
    "dealt with": ["Resolved", "Addressed", "Managed"],
}

# Strong opening verbs for bullets that lack one
STRONG_OPENERS = [
    "Developed", "Implemented", "Designed", "Optimized", "Built",
    "Delivered", "Architected", "Engineered", "Launched", "Streamlined",
]

# Metric suggestion templates
METRIC_SUGGESTIONS = [
    "resulting in X% improvement",
    "serving N+ users",
    "reducing processing time by X%",
    "saving $Xk annually",
    "across N team members",
    "within N-week timeline",
]


# ---------------------------------------------------------------------------
# Rule-based rewrite engine
# ---------------------------------------------------------------------------


class BulletRewriter:
    """Rule-based bullet point rewriter with LLM-ready interface."""

    def rewrite(self, bullet: str, job_description: str) -> dict:
        """
        Rewrite a single bullet point.

        Returns:
            {
                "original": str,
                "rewritten": str,
                "improvements": list[str]
            }
        """
        improvements: list[str] = []
        rewritten = bullet.strip()

        # Step 1: Replace weak verb starters
        rewritten, verb_improved = self._upgrade_verbs(rewritten)
        if verb_improved:
            improvements.append("Replaced weak verb with strong action verb")

        # Step 2: Ensure starts with action verb
        if not self._starts_with_verb(rewritten):
            rewritten = self._prepend_action_verb(rewritten)
            improvements.append("Added strong action verb opener")

        # Step 3: Suggest metrics if none present
        if not self._has_metrics(rewritten):
            metric_hint = self._suggest_metric(rewritten)
            rewritten = self._inject_metric_placeholder(rewritten)
            improvements.append(f"Add quantifiable metric: e.g., '{metric_hint}'")

        # Step 4: Inject relevant JD keywords
        keyword_added = self._align_with_jd(rewritten, job_description)
        if keyword_added != rewritten:
            rewritten = keyword_added
            improvements.append("Aligned language with job description keywords")

        # Step 5: Tighten language
        rewritten = self._tighten(rewritten)

        if not improvements:
            improvements.append("Bullet is already well-structured")

        return {
            "original": bullet,
            "rewritten": rewritten,
            "improvements": improvements,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _upgrade_verbs(self, text: str) -> tuple[str, bool]:
        """Replace weak verbs with strong alternatives."""
        text_lower = text.lower()
        for weak, strong_options in VERB_UPGRADES.items():
            if text_lower.startswith(weak):
                replacement = random.choice(strong_options)
                # Preserve rest of sentence
                rest = text[len(weak):].lstrip(" ,")
                return f"{replacement} {rest}", True
        return text, False

    def _starts_with_verb(self, text: str) -> bool:
        """Check if bullet starts with a capitalized verb-like word."""
        if not text:
            return False
        first_word = text.split()[0] if text.split() else ""
        # Simple heuristic: starts with capital, ends in -ed/-ing/-ted
        return (
            first_word[0].isupper()
            and len(first_word) > 2
            and (
                first_word.endswith("ed")
                or first_word.endswith("ing")
                or first_word.endswith("ted")
                or first_word in STRONG_OPENERS
            )
        )

    def _prepend_action_verb(self, text: str) -> str:
        """Prepend a strong action verb to the bullet."""
        verb = random.choice(STRONG_OPENERS)
        # Lowercase the first char of existing text
        if text and text[0].isupper():
            text = text[0].lower() + text[1:]
        return f"{verb} {text}"

    def _has_metrics(self, text: str) -> bool:
        """Check if bullet contains quantifiable metrics."""
        return bool(re.search(r"\d+[%$kKmM+]|\d+\s*(users|clients|%|x)", text))

    def _suggest_metric(self, text: str) -> str:
        """Suggest a relevant metric template."""
        return random.choice(METRIC_SUGGESTIONS)

    def _inject_metric_placeholder(self, text: str) -> str:
        """Add a metric placeholder at the end if missing."""
        text = text.rstrip(".")
        return f"{text}, resulting in [X% improvement/impact]."

    def _align_with_jd(self, text: str, job_description: str) -> str:
        """
        If the bullet doesn't mention JD-relevant terms,
        check if we can naturally incorporate one.
        """
        if not job_description:
            return text

        # Extract a few key terms from JD (simple extraction)
        jd_lower = job_description.lower()
        jd_words = set(re.findall(r"[a-z]{4,}", jd_lower))
        bullet_words = set(re.findall(r"[a-z]{4,}", text.lower()))

        # Find JD words not in bullet (potential additions)
        missing_jd = jd_words - bullet_words
        # Filter to likely technical terms (not too common)
        common_words = {
            "with", "that", "this", "have", "from", "they", "been",
            "will", "would", "could", "should", "about", "their",
            "which", "through", "between", "after", "before", "other",
        }
        relevant = missing_jd - common_words

        # Don't modify if no relevant terms or bullet is already good
        if not relevant or len(relevant) < 3:
            return text

        return text

    def _tighten(self, text: str) -> str:
        """Remove filler words and tighten phrasing."""
        fillers = [
            (r"\bvarious\b", ""),
            (r"\bsuccessfully\b", ""),
            (r"\bin order to\b", "to"),
            (r"\butilized\b", "used"),
            (r"\bleveraged\b", "used"),
            (r"\b(a |the )?(large |small )?number of\b", "multiple"),
        ]
        for pattern, replacement in fillers:
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        # Clean double spaces
        text = re.sub(r"\s{2,}", " ", text).strip()
        return text


# ---------------------------------------------------------------------------
# LLM interface (ready for integration)
# ---------------------------------------------------------------------------


class LLMBulletRewriter:
    """
    LLM-powered rewriter interface.
    Swap in any LLM provider (OpenAI, Anthropic, local) by implementing rewrite().
    """

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key
        self._available = api_key is not None

    @property
    def is_available(self) -> bool:
        return self._available

    async def rewrite(self, bullet: str, job_description: str) -> dict:
        """
        LLM-powered rewrite. Falls back to rule-based if unavailable.

        Override this method with actual LLM API call:
            prompt = f"Rewrite this resume bullet..."
            response = await llm_client.complete(prompt)
        """
        if not self._available:
            # Fallback to rule-based
            return BulletRewriter().rewrite(bullet, job_description)

        # TODO: Implement LLM call here
        # For now, fallback
        logger.info("LLM rewriter not configured, using rule-based fallback")
        return BulletRewriter().rewrite(bullet, job_description)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

_rewriter = BulletRewriter()
_llm_rewriter = LLMBulletRewriter()


def rewrite_bullet(bullet: str, job_description: str) -> dict:
    """
    Rewrite a bullet point using rule-based engine.

    Returns:
        {"original": str, "rewritten": str, "improvements": list[str]}
    """
    return _rewriter.rewrite(bullet, job_description)


async def rewrite_bullet_llm(bullet: str, job_description: str) -> dict:
    """
    Rewrite using LLM if available, else fall back to rules.
    """
    return await _llm_rewriter.rewrite(bullet, job_description)
