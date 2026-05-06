"""
resumes.py
----------
API routes for resume upload, retrieval, and insights.
"""

import logging
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.database import get_db
from app.models.schemas import ParsedResume
from app.models.schemas_v2 import ResumeInsight, ResumeUploadResponse
from app.repositories.analysis_repository import AnalysisRepository
from app.services.resume_storage_service import ResumeStorageService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resumes", tags=["resumes"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "doc"}
MAX_FILE_SIZE = settings.max_file_size_mb * 1024 * 1024


# ---------------------------------------------------------------------------
# POST /resumes — Upload and store a resume
# ---------------------------------------------------------------------------


@router.post("", response_model=ResumeUploadResponse, status_code=201)
async def upload_resume(
    resume: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    user_id: str | None = Form(None, description="Optional user UUID"),
    db: AsyncSession = Depends(get_db),
):
    """Upload a resume, parse it, generate embedding, and store persistently."""

    # Validate extension
    if not resume.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")
    ext = resume.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: .{ext}")

    # Read and validate size
    file_bytes = await resume.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large.")

    # Parse user_id
    parsed_user_id = None
    if user_id:
        try:
            parsed_user_id = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid user_id format.")

    try:
        service = ResumeStorageService(db)
        stored = await service.upload_and_store(
            file_bytes=file_bytes,
            filename=resume.filename,
            user_id=parsed_user_id,
        )

        parsed = ParsedResume(**stored.parsed_json)

        return ResumeUploadResponse(
            id=stored.id,
            file_name=stored.file_name,
            skills=parsed.skills,
            experience_count=len(parsed.experience),
            created_at=stored.created_at,
        )

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:
        logger.exception("Resume upload failed")
        raise HTTPException(status_code=500, detail="Failed to process resume.")


# ---------------------------------------------------------------------------
# GET /resumes/{id}/insights — Score history + suggestions
# ---------------------------------------------------------------------------


@router.get("/{resume_id}/insights", response_model=ResumeInsight)
async def get_resume_insights(
    resume_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Return score history, missing skills, and improvement suggestions."""

    service = ResumeStorageService(db)
    resume = await service.get_resume(resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found.")

    # Fetch analyses
    analysis_repo = AnalysisRepository(db)
    analyses = await analysis_repo.get_by_resume(resume_id, limit=50)

    score_history = [
        {
            "analysis_id": str(a.id),
            "final_score": a.final_score,
            "keyword_score": a.keyword_score,
            "semantic_score": a.semantic_score,
            "ats_score": a.ats_score,
            "created_at": a.created_at.isoformat(),
        }
        for a in analyses
        if a.status == "completed"
    ]

    # Aggregate missing skills across recent analyses
    all_missing: dict[str, int] = {}
    recent_suggestions: list[str] = []
    for a in analyses[:5]:
        if a.status == "completed":
            for kw in (a.missing_keywords or []):
                all_missing[kw] = all_missing.get(kw, 0) + 1
            recent_suggestions.extend(a.feedback or [])

    top_missing = sorted(all_missing, key=all_missing.get, reverse=True)[:15]
    unique_suggestions = list(dict.fromkeys(recent_suggestions))[:10]

    return ResumeInsight(
        resume_id=resume.id,
        file_name=resume.file_name,
        total_analyses=len(analyses),
        score_history=score_history,
        top_missing_skills=top_missing,
        suggestions=unique_suggestions,
    )
