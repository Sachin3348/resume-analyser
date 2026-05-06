"""
analysis.py
-----------
API routes for triggering and retrieving analyses.
"""

import asyncio
import logging
import uuid

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_db
from app.models.schemas_v2 import AnalysisResult, AnalyzeRequest, AnalyzeResponse
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.resume_repository import ResumeRepository
from app.workers.background import dispatch_analysis

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analysis", tags=["analysis"])


# ---------------------------------------------------------------------------
# POST /analysis — Trigger async analysis
# ---------------------------------------------------------------------------


@router.post("", response_model=AnalyzeResponse, status_code=202)
async def create_analysis(
    request: AnalyzeRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Trigger an analysis for a stored resume against a job description.
    Returns immediately with analysis_id; processing runs in background.
    """
    # Validate resume exists
    resume_repo = ResumeRepository(db)
    resume = await resume_repo.get_by_id(request.resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found.")

    # Create pending analysis record
    analysis_repo = AnalysisRepository(db)
    analysis = await analysis_repo.create(
        resume_id=request.resume_id,
        job_description=request.job_description,
    )

    # Commit so background task can read it
    await db.commit()

    # Dispatch background processing
    background_tasks.add_task(
        asyncio.to_thread,
        lambda: asyncio.run(
            dispatch_analysis(analysis.id, request.resume_id, request.job_description)
        ),
    )

    logger.info("Analysis %s queued for resume %s", analysis.id, request.resume_id)

    return AnalyzeResponse(
        analysis_id=analysis.id,
        status="pending",
        message="Analysis queued for processing.",
    )


# ---------------------------------------------------------------------------
# GET /analysis/{id} — Retrieve analysis result
# ---------------------------------------------------------------------------


@router.get("/{analysis_id}", response_model=AnalysisResult)
async def get_analysis(
    analysis_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Retrieve analysis result by ID. May still be processing."""
    analysis_repo = AnalysisRepository(db)
    analysis = await analysis_repo.get_by_id(analysis_id)

    if analysis is None:
        raise HTTPException(status_code=404, detail="Analysis not found.")

    return AnalysisResult(
        id=analysis.id,
        resume_id=analysis.resume_id,
        status=analysis.status,
        final_score=analysis.final_score,
        keyword_score=analysis.keyword_score,
        semantic_score=analysis.semantic_score,
        ats_score=analysis.ats_score,
        experience_score=analysis.experience_score,
        skill_coverage_score=analysis.skill_coverage_score,
        extra_scores=analysis.extra_scores or {},
        missing_keywords=analysis.missing_keywords or [],
        feedback=analysis.feedback or [],
        created_at=analysis.created_at,
    )
