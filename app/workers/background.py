"""
background.py
-------------
Background task dispatcher.
Uses FastAPI BackgroundTasks for simplicity.
Can be swapped for Celery + Redis for horizontal scaling.
"""

import logging
import uuid

from app.models.database import async_session_factory
from app.workers.analysis_worker import run_analysis

logger = logging.getLogger(__name__)


async def dispatch_analysis(
    analysis_id: uuid.UUID,
    resume_id: uuid.UUID,
    job_description: str,
) -> None:
    """
    Entry point for background analysis execution.
    Creates its own DB session (independent of request lifecycle).
    """
    logger.info("Dispatching background analysis: %s", analysis_id)

    async with async_session_factory() as session:
        try:
            await run_analysis(
                analysis_id=analysis_id,
                resume_id=resume_id,
                job_description=job_description,
                session=session,
            )
        except Exception as exc:
            logger.exception("Background dispatch failed for %s: %s", analysis_id, exc)
