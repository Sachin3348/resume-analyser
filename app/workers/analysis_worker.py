"""
analysis_worker.py
------------------
Background worker that performs the full analysis pipeline.
Designed to run via FastAPI BackgroundTasks or as a standalone Celery task.
"""

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import ParsedResume
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.resume_repository import ResumeRepository
from app.services.ats_service import compute_ats_score
from app.services.embedding_service import compute_semantic_similarity
from app.services.feedback_service import generate_feedback
from app.services.keyword_service import compute_keyword_score, extract_keywords
from app.services.scoring_service_v2 import (
    compute_experience_score,
    compute_final_score_v2,
    compute_skill_coverage_score,
)
from app.utils.skill_mapper import normalize_skills

logger = logging.getLogger(__name__)


async def run_analysis(
    analysis_id: uuid.UUID,
    resume_id: uuid.UUID,
    job_description: str,
    session: AsyncSession,
) -> None:
    """
    Execute the full analysis pipeline in the background.

    Steps:
    1. Fetch resume parsed data
    2. Extract JD keywords
    3. Compute all scores
    4. Generate feedback
    5. Persist results

    On failure, marks the analysis as failed with error details.
    """
    analysis_repo = AnalysisRepository(session)
    resume_repo = ResumeRepository(session)

    try:
        # Mark as processing
        await analysis_repo.update_status(analysis_id, "processing")

        # 1. Fetch resume
        resume = await resume_repo.get_by_id(resume_id)
        if resume is None:
            raise ValueError(f"Resume {resume_id} not found")

        parsed = ParsedResume(**resume.parsed_json)

        # Normalize skills for better matching
        parsed.skills = normalize_skills(parsed.skills)

        logger.info(
            "Running analysis %s: resume=%s, jd_len=%d",
            analysis_id, resume_id, len(job_description),
        )

        # 2. Extract keywords from JD
        job_keywords = extract_keywords(job_description)

        # 3. Compute scores
        keyword_score, missing_keywords = compute_keyword_score(parsed, job_keywords)

        semantic_score = await compute_semantic_similarity(
            resume_id, parsed.raw_text, job_description, session
        )

        ats_score = compute_ats_score(parsed)
        experience_score = compute_experience_score(parsed)
        skill_coverage_score = compute_skill_coverage_score(parsed, job_keywords)

        # 4. Final score (V2 formula)
        final_score = compute_final_score_v2(
            keyword_score=keyword_score,
            semantic_score=semantic_score,
            ats_score=ats_score,
            experience_score=experience_score,
            skill_coverage_score=skill_coverage_score,
        )

        # 5. Generate feedback
        feedback = generate_feedback(parsed, missing_keywords, ats_score)

        # 6. Persist results
        await analysis_repo.save_results(
            analysis_id=analysis_id,
            keyword_score=keyword_score,
            semantic_score=semantic_score,
            ats_score=ats_score,
            experience_score=experience_score,
            skill_coverage_score=skill_coverage_score,
            final_score=final_score,
            extra_scores={
                "keyword_count": len(job_keywords),
                "skills_found": len(parsed.skills),
            },
            feedback=feedback,
            missing_keywords=missing_keywords,
        )

        await session.commit()
        logger.info("Analysis %s completed: final_score=%.1f", analysis_id, final_score)

    except Exception as exc:
        logger.exception("Analysis %s failed: %s", analysis_id, exc)
        await session.rollback()
        # Re-open to mark failed
        try:
            await analysis_repo.mark_failed(analysis_id, str(exc))
            await session.commit()
        except Exception:
            logger.exception("Failed to mark analysis %s as failed", analysis_id)
