"""
embedding_service.py
--------------------
Manages embedding generation and persistent storage via pgvector.
Avoids recomputation by checking DB first.
"""

import logging
import uuid

import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.repositories.resume_repository import ResumeRepository

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Model singleton
# ---------------------------------------------------------------------------
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    """Lazy-load sentence-transformer model."""
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", settings.embedding_model)
        _model = SentenceTransformer(settings.embedding_model)
    return _model


# ---------------------------------------------------------------------------
# Core embedding generation
# ---------------------------------------------------------------------------


def generate_embedding(text: str) -> list[float]:
    """
    Generate a 384-dim embedding vector for input text.
    Truncates to ~4000 chars to stay within model token limits.
    Returns a plain list[float] compatible with pgvector.
    """
    if not text.strip():
        return [0.0] * 384

    model = _get_model()
    truncated = text[:4000]
    embedding = model.encode(truncated, normalize_embeddings=True)
    return embedding.tolist()


def compute_cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Compute cosine similarity between two embedding vectors."""
    a = np.array(vec_a)
    b = np.array(vec_b)
    dot = np.dot(a, b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))


# ---------------------------------------------------------------------------
# Persistent embedding operations
# ---------------------------------------------------------------------------


async def get_or_create_resume_embedding(
    resume_id: uuid.UUID,
    resume_text: str,
    session: AsyncSession,
) -> list[float]:
    """
    Retrieve existing embedding from DB, or generate and persist it.
    Avoids recomputation on repeated analyses.
    """
    repo = ResumeRepository(session)
    resume = await repo.get_by_id(resume_id)

    if resume is None:
        raise ValueError(f"Resume {resume_id} not found.")

    # Return cached embedding if available
    if resume.embedding is not None:
        logger.debug("Using cached embedding for resume %s", resume_id)
        return list(resume.embedding)

    # Generate and persist
    logger.info("Generating embedding for resume %s", resume_id)
    embedding = generate_embedding(resume_text)
    await repo.update_embedding(resume_id, embedding)

    return embedding


async def get_text_embedding(text: str) -> list[float]:
    """
    Generate embedding for arbitrary text (e.g., job description).
    Not persisted — used for on-the-fly comparison.
    """
    return generate_embedding(text)


async def compute_semantic_similarity(
    resume_id: uuid.UUID,
    resume_text: str,
    job_description: str,
    session: AsyncSession,
) -> float:
    """
    Compute semantic similarity score (0-100) between resume and JD.
    Uses persistent embeddings for the resume side.
    """
    resume_embedding = await get_or_create_resume_embedding(
        resume_id, resume_text, session
    )
    jd_embedding = generate_embedding(job_description)

    similarity = compute_cosine_similarity(resume_embedding, jd_embedding)

    # Scale from typical cosine range [0.2, 0.85] → [0, 100]
    scaled = (similarity - 0.2) / (0.85 - 0.2) * 100
    scaled = max(0.0, min(100.0, scaled))

    logger.info(
        "Semantic similarity: %.1f (raw cosine: %.4f)", scaled, similarity
    )
    return round(scaled, 2)
