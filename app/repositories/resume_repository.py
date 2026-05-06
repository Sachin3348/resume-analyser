"""
resume_repository.py
--------------------
Data access layer for resumes and resume versions.
Pure DB operations — no business logic.
"""

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tables import ResumeModel, ResumeVersionModel

logger = logging.getLogger(__name__)


class ResumeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # ------------------------------------------------------------------
    # Resume CRUD
    # ------------------------------------------------------------------

    async def create(
        self,
        file_name: str,
        parsed_json: dict,
        user_id: uuid.UUID | None = None,
        file_url: str | None = None,
        embedding: list[float] | None = None,
    ) -> ResumeModel:
        """Create a new resume record."""
        resume = ResumeModel(
            file_name=file_name,
            user_id=user_id,
            file_url=file_url,
            parsed_json=parsed_json,
            embedding=embedding,
        )
        self.session.add(resume)
        await self.session.flush()
        logger.info("Created resume id=%s file=%s", resume.id, file_name)
        return resume

    async def get_by_id(self, resume_id: uuid.UUID) -> ResumeModel | None:
        """Fetch a resume by ID."""
        result = await self.session.execute(
            select(ResumeModel).where(ResumeModel.id == resume_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(
        self, user_id: uuid.UUID, limit: int = 20
    ) -> list[ResumeModel]:
        """Fetch all resumes for a user, newest first."""
        result = await self.session.execute(
            select(ResumeModel)
            .where(ResumeModel.user_id == user_id)
            .order_by(ResumeModel.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update_embedding(
        self, resume_id: uuid.UUID, embedding: list[float]
    ) -> None:
        """Update the embedding vector for a resume."""
        resume = await self.get_by_id(resume_id)
        if resume:
            resume.embedding = embedding
            await self.session.flush()
            logger.info("Updated embedding for resume id=%s", resume_id)

    async def update_parsed_json(
        self, resume_id: uuid.UUID, parsed_json: dict
    ) -> None:
        """Update parsed JSON and create a new version."""
        resume = await self.get_by_id(resume_id)
        if not resume:
            return
        resume.parsed_json = parsed_json
        await self.session.flush()

    # ------------------------------------------------------------------
    # Versioning
    # ------------------------------------------------------------------

    async def create_version(
        self, resume_id: uuid.UUID, parsed_json: dict
    ) -> ResumeVersionModel:
        """Create a new version snapshot of the resume."""
        # Get next version number
        result = await self.session.execute(
            select(func.coalesce(func.max(ResumeVersionModel.version_number), 0))
            .where(ResumeVersionModel.resume_id == resume_id)
        )
        current_max = result.scalar_one()
        next_version = current_max + 1

        version = ResumeVersionModel(
            resume_id=resume_id,
            version_number=next_version,
            parsed_json=parsed_json,
        )
        self.session.add(version)
        await self.session.flush()
        logger.info("Created version %d for resume %s", next_version, resume_id)
        return version

    async def get_versions(
        self, resume_id: uuid.UUID
    ) -> list[ResumeVersionModel]:
        """Get all versions of a resume, ordered by version number."""
        result = await self.session.execute(
            select(ResumeVersionModel)
            .where(ResumeVersionModel.resume_id == resume_id)
            .order_by(ResumeVersionModel.version_number.desc())
        )
        return list(result.scalars().all())
