"""
resume_storage_service.py
-------------------------
Orchestrates resume upload, parsing, embedding generation,
and version management.
"""

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import ParsedResume
from app.models.tables import ResumeModel
from app.repositories.resume_repository import ResumeRepository
from app.services.embedding_service import generate_embedding
from app.services.parser_service import parse_resume

logger = logging.getLogger(__name__)


class ResumeStorageService:
    """Handles resume lifecycle: upload, parse, store, version."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResumeRepository(session)

    # ------------------------------------------------------------------
    # Upload & initial storage
    # ------------------------------------------------------------------

    async def upload_and_store(
        self,
        file_bytes: bytes,
        filename: str,
        user_id: uuid.UUID | None = None,
    ) -> ResumeModel:
        """
        Full upload pipeline:
        1. Parse resume into structured JSON
        2. Generate embedding
        3. Persist to DB
        4. Create initial version (v1)
        """
        logger.info("Processing upload: %s (user=%s)", filename, user_id)

        # 1. Parse
        parsed: ParsedResume = await parse_resume(file_bytes, filename)
        parsed_dict = parsed.model_dump()

        # 2. Generate embedding from raw text
        embedding = generate_embedding(parsed.raw_text)

        # 3. Store resume
        resume = await self.repo.create(
            file_name=filename,
            parsed_json=parsed_dict,
            user_id=user_id,
            embedding=embedding,
        )

        # 4. Create initial version
        await self.repo.create_version(
            resume_id=resume.id,
            parsed_json=parsed_dict,
        )

        logger.info(
            "Resume stored: id=%s skills=%d exp=%d",
            resume.id, len(parsed.skills), len(parsed.experience),
        )
        return resume

    # ------------------------------------------------------------------
    # Re-parse and version
    # ------------------------------------------------------------------

    async def reparse_and_version(
        self,
        resume_id: uuid.UUID,
        file_bytes: bytes,
        filename: str,
    ) -> ResumeModel:
        """
        Re-upload a resume: parse new version, update record,
        create version snapshot, regenerate embedding.
        """
        resume = await self.repo.get_by_id(resume_id)
        if resume is None:
            raise ValueError(f"Resume {resume_id} not found.")

        # Parse new content
        parsed = await parse_resume(file_bytes, filename)
        parsed_dict = parsed.model_dump()

        # Update main record
        await self.repo.update_parsed_json(resume_id, parsed_dict)

        # Regenerate embedding
        embedding = generate_embedding(parsed.raw_text)
        await self.repo.update_embedding(resume_id, embedding)

        # Create new version
        await self.repo.create_version(
            resume_id=resume_id,
            parsed_json=parsed_dict,
        )

        # Refresh
        resume = await self.repo.get_by_id(resume_id)
        logger.info("Resume %s re-parsed and versioned", resume_id)
        return resume

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    async def get_resume(self, resume_id: uuid.UUID) -> ResumeModel | None:
        """Fetch a resume by ID."""
        return await self.repo.get_by_id(resume_id)

    async def get_parsed_data(self, resume_id: uuid.UUID) -> ParsedResume:
        """Fetch and return structured parsed data for a resume."""
        resume = await self.repo.get_by_id(resume_id)
        if resume is None:
            raise ValueError(f"Resume {resume_id} not found.")
        return ParsedResume(**resume.parsed_json)

    async def get_version_history(self, resume_id: uuid.UUID) -> list[dict]:
        """Return version history metadata."""
        versions = await self.repo.get_versions(resume_id)
        return [
            {
                "version": v.version_number,
                "created_at": v.created_at.isoformat(),
                "skills_count": len(v.parsed_json.get("skills", [])),
                "experience_count": len(v.parsed_json.get("experience", [])),
            }
            for v in versions
        ]
