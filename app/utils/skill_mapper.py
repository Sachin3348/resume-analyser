"""
skill_mapper.py
---------------
Normalizes skill names, resolves aliases, and deduplicates.
Uses a curated alias map + rapidfuzz for fuzzy matching.
"""

import logging
from functools import lru_cache

from rapidfuzz import fuzz, process

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Canonical skill alias map
# Key = canonical name, Values = known aliases/variations
# ---------------------------------------------------------------------------
SKILL_ALIASES: dict[str, list[str]] = {
    "javascript": ["js", "java script", "ecmascript", "es6", "es2015"],
    "typescript": ["ts", "type script"],
    "python": ["py", "python3", "python 3"],
    "react": ["reactjs", "react.js", "react js"],
    "angular": ["angularjs", "angular.js", "angular js", "angular 2+"],
    "vue": ["vuejs", "vue.js", "vue js", "vue 3"],
    "node.js": ["nodejs", "node", "node js"],
    "next.js": ["nextjs", "next js", "next"],
    "express": ["expressjs", "express.js"],
    "django": ["django rest framework", "drf"],
    "fastapi": ["fast api"],
    "flask": [],
    "spring": ["spring boot", "springboot", "spring framework"],
    "c++": ["cpp", "c plus plus", "cplusplus"],
    "c#": ["csharp", "c sharp", "c-sharp"],
    "go": ["golang", "go lang"],
    "rust": ["rustlang"],
    "ruby": ["ruby on rails", "ror", "rails"],
    "swift": [],
    "kotlin": [],
    "java": [],
    "php": [],
    "docker": ["docker compose", "docker-compose"],
    "kubernetes": ["k8s", "kube"],
    "aws": ["amazon web services", "amazon aws"],
    "azure": ["microsoft azure", "ms azure"],
    "gcp": ["google cloud", "google cloud platform"],
    "terraform": ["tf", "hashicorp terraform"],
    "jenkins": ["jenkins ci"],
    "ci/cd": ["ci cd", "cicd", "continuous integration", "continuous deployment"],
    "git": ["github", "gitlab", "bitbucket"],
    "sql": ["structured query language"],
    "postgresql": ["postgres", "psql", "pgsql"],
    "mysql": ["my sql"],
    "mongodb": ["mongo", "mongo db"],
    "redis": [],
    "elasticsearch": ["elastic search", "elastic", "es"],
    "kafka": ["apache kafka"],
    "rabbitmq": ["rabbit mq", "rabbit"],
    "graphql": ["graph ql"],
    "rest": ["rest api", "restful", "restful api"],
    "html": ["html5", "html 5"],
    "css": ["css3", "css 3"],
    "sass": ["scss"],
    "tailwind": ["tailwindcss", "tailwind css"],
    "webpack": [],
    "vite": ["vitejs"],
    "machine learning": ["ml", "machine-learning"],
    "deep learning": ["dl", "deep-learning"],
    "nlp": ["natural language processing"],
    "tensorflow": ["tf", "tensor flow"],
    "pytorch": ["torch", "py torch"],
    "pandas": [],
    "numpy": [],
    "scikit-learn": ["sklearn", "scikit learn"],
    "spark": ["apache spark", "pyspark"],
    "hadoop": ["apache hadoop"],
    "airflow": ["apache airflow"],
    "linux": ["unix", "ubuntu", "centos", "debian"],
    "agile": ["agile methodology", "agile development"],
    "scrum": ["scrum master"],
    "jira": ["atlassian jira"],
    "figma": [],
    "power bi": ["powerbi", "power-bi"],
    "tableau": [],
}

# Build reverse lookup: alias → canonical
_ALIAS_TO_CANONICAL: dict[str, str] = {}
_ALL_CANONICAL: list[str] = []


def _build_lookup():
    """Build the reverse alias map on first use."""
    if _ALIAS_TO_CANONICAL:
        return
    for canonical, aliases in SKILL_ALIASES.items():
        _ALIAS_TO_CANONICAL[canonical] = canonical
        _ALL_CANONICAL.append(canonical)
        for alias in aliases:
            _ALIAS_TO_CANONICAL[alias.lower()] = canonical


_build_lookup()


# ---------------------------------------------------------------------------
# Normalization functions
# ---------------------------------------------------------------------------


def normalize_skill(skill: str) -> str:
    """
    Normalize a single skill name to its canonical form.

    Strategy:
    1. Exact match in alias map
    2. Fuzzy match (score >= 85) against all known aliases
    3. Return cleaned original if no match
    """
    cleaned = skill.strip().lower()

    if not cleaned:
        return cleaned

    # 1. Exact match
    if cleaned in _ALIAS_TO_CANONICAL:
        return _ALIAS_TO_CANONICAL[cleaned]

    # 2. Fuzzy match against all known aliases
    all_known = list(_ALIAS_TO_CANONICAL.keys())
    result = process.extractOne(
        cleaned,
        all_known,
        scorer=fuzz.ratio,
        score_cutoff=85,
    )

    if result:
        matched_alias, score, _ = result
        canonical = _ALIAS_TO_CANONICAL[matched_alias]
        logger.debug("Fuzzy matched '%s' → '%s' (score=%d)", skill, canonical, score)
        return canonical

    # 3. No match — return cleaned original
    return cleaned


def normalize_skills(skills: list[str]) -> list[str]:
    """
    Normalize and deduplicate a list of skills.
    Returns sorted unique canonical skill names.
    """
    normalized: set[str] = set()
    for skill in skills:
        canonical = normalize_skill(skill)
        if canonical:
            normalized.add(canonical)

    result = sorted(normalized)
    logger.debug("Normalized %d skills → %d unique", len(skills), len(result))
    return result


def get_canonical_skills() -> list[str]:
    """Return all known canonical skill names."""
    return list(SKILL_ALIASES.keys())


def find_skill_gaps(
    resume_skills: list[str], job_keywords: list[str]
) -> list[str]:
    """
    Compare normalized resume skills against JD keywords.
    Returns missing skills that the resume should add.
    """
    normalized_resume = set(normalize_skill(s) for s in resume_skills)
    normalized_jd = set(normalize_skill(k) for k in job_keywords)

    # Only report gaps for skills we recognize as canonical
    canonical_set = set(SKILL_ALIASES.keys())
    gaps = (normalized_jd - normalized_resume) & canonical_set

    return sorted(gaps)
