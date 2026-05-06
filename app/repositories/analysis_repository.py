"""
analysis_repository.py
----------------------
Data access layer for analysis records.
Pure DB operations — no business logic.
"""

import logging
import uuid

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tables import AnalysisModel

logger = logging.getLogger(__name__)


class AnalysisRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    async def create(
        self,
        resume_id: uuid.UUID,
        job_description: str,
    ) -> AnalysisModel:
        """Create a new pending analysis record."""
        analysis = AnalysisModel(
            resume_id=resume_id,
            job_description=job_description,
            status="pending",
        )
        self.session.add(analysis)
        await self.session.flush()
        logger.info("Created analysis id=%s for resume=%s", analysis.id, resume_id)
        return analysis

    async def get_by_id(self, analysis_id: uuid.UUID) -> AnalysisModel | None:
        """Fetch an analysis by ID."""
        result = await self.session.execute(
            select(AnalysisModel).where(AnalysisModel.id == analysis_id)
        )
        return result.scalar_one_or_none()

    async def get_by_resume(
        self, resume_id: uuid.UUID, limit: int = 20
    ) -> list[AnalysisModel]:
        """Fetch all analyses for a resume, newest first."""
        result = await self.session.execute(
            select(AnalysisModel)
            .where(AnalysisModel.resume_id == resume_id)
            .order_by(AnalysisModel.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update_status(
        self, analysis_id: uuid.UUID, status: str
    ) -> None:
        """Update analysis status."""
        await self.session.execute(
            update(AnalysisModel)
            .where(AnalysisModel.id == analysis_id)
            .values(status=status)
        )
        await self.session.flush()

    async def save_results(
        self,
        analysis_id: uuid.UUID,
        *,
        keyword_score: float,
        semantic_score: float,
        ats_score: float,
        experience_score: float,
        skill_coverage_score: float,
        final_score: float,
        extra_scores: dict | None = None,
        feedback: list | None = None,
        missing_keywords: list | None = None,
    ) -> None:
        """Persist completed analysis results."""
        await self.session.execute(
            update(AnalysisModel)
            .where(AnalysisModel.id == analysis_id)
            .values(
                keyword_score=keyword_score,
                semantic_score=semantic_score,
                ats_score=ats_score,
                experience_score=experience_score,
                skill_coverage_score=skill_coverage_score,
                final_score=final_score,
                extra_scores=extra_scores or {},
                feedback=feedback or [],
                missing_keywords=missing_keywords or [],
                status="completed",
            )
        )
        await self.session.flush()
        logger.info(
            "Saved results for analysis %s — final_score=%.1f",
            analysis_id, final_score,
        )

    async def mark_failed(
        self, analysis_id: uuid.UUID, error: str | None = None
    ) -> None:
        """Mark analysis as failed."""
        extra = {"error": error} if error else {}
        await self.session.execute(
            update(AnalysisModel)
            .where(AnalysisModel.id == analysis_id)
            .values(status="failed", extra_scores=extra)
        )
        await self.session.flush()
        logger.warning("Analysis %s marked as failed: %s", analysis_id, error)
