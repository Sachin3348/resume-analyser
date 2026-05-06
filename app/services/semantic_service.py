"""
semantic_service.py
-------------------
Generates sentence-transformer embeddings for resume and job description,
then computes cosine similarity as a semantic relevance score.
"""

import logging

import numpy as np
from sentence_transformers import SentenceTransformer

from app.config import settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Model singleton (loaded once)
# ---------------------------------------------------------------------------
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    """Lazy-load the sentence-transformer model."""
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model)
    return _model


# ---------------------------------------------------------------------------
# Embedding generation
# ---------------------------------------------------------------------------


def generate_embedding(text: str) -> np.ndarray:
    """Generate a single embedding vector for the given text."""
    model = _get_model()
    # Truncate to model's max sequence length worth of text (~512 tokens ≈ 2000 chars)
    truncated = text[:4000]
    embedding = model.encode(truncated, normalize_embeddings=True)
    return embedding


# ---------------------------------------------------------------------------
# Cosine similarity
# ---------------------------------------------------------------------------


def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Compute cosine similarity between two vectors."""
    dot = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def compute_semantic_score(resume_text: str, job_description: str) -> float:
    """
    Compute semantic similarity between resume and job description.

    Returns a score from 0 to 100.
    Strategy: encode both texts, compute cosine similarity, scale to 0-100.
    """
    if not resume_text.strip() or not job_description.strip():
        return 0.0

    resume_embedding = generate_embedding(resume_text)
    jd_embedding = generate_embedding(job_description)

    similarity = cosine_similarity(resume_embedding, jd_embedding)

    # Cosine similarity for relevant docs is typically 0.3-0.8
    # Scale: map [0.2, 0.85] → [0, 100] for more meaningful scores
    scaled = (similarity - 0.2) / (0.85 - 0.2) * 100
    scaled = max(0.0, min(100.0, scaled))

    logger.info(
        "Semantic score: %.1f (raw cosine: %.4f)", scaled, similarity
    )

    return round(scaled, 2)
