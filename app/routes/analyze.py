"""
analyze.py
----------
Main API route for resume analysis.
POST /analyze-resume accepts a resume file + job description text.
"""

import logging

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import settings
from app.models.schemas import AnalysisResponse
from app.services.ats_service import compute_ats_score
from app.services.feedback_service import generate_feedback
from app.services.keyword_service import compute_keyword_score, extract_keywords
from app.services.parser_service import parse_resume
from app.services.scoring_service import compute_final_score
from app.services.semantic_service import compute_semantic_score

logger = logging.getLogger(__name__)

router = APIRouter()

ALLOWED_EXTENSIONS = {"pdf", "docx", "doc"}
MAX_FILE_SIZE = settings.max_file_size_mb * 1024 * 1024  # bytes


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------


def _validate_file(file: UploadFile) -> None:
    """Validate uploaded file type and size."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    ext = file.filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: .{ext}. Allowed: {ALLOWED_EXTENSIONS}",
        )


# ---------------------------------------------------------------------------
# Main endpoint
# ---------------------------------------------------------------------------


@router.post("/analyze-resume", response_model=AnalysisResponse)
async def analyze_resume(
    resume: UploadFile = File(..., description="Resume file (PDF or DOCX)"),
    job_description: str = Form(..., description="Job description text"),
):
    """
    Analyze a resume against a job description.

    Returns keyword score, semantic score, ATS score, final score,
    missing keywords, and improvement suggestions.
    """
    # --- Validation ---
    _validate_file(resume)

    if not job_description.strip() or len(job_description.strip()) < 20:
        raise HTTPException(
            status_code=400,
            detail="Job description must be at least 20 characters.",
        )

    # --- Read file ---
    file_bytes = await resume.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {settings.max_file_size_mb}MB.",
        )

    try:
        # --- Step 1: Parse resume ---
        parsed = await parse_resume(file_bytes, resume.filename)

        # --- Step 2: Keyword analysis ---
        job_keywords = extract_keywords(job_description)
        keyword_score, missing_keywords = compute_keyword_score(parsed, job_keywords)

        # --- Step 3: Semantic similarity ---
        semantic_score = compute_semantic_score(parsed.raw_text, job_description)

        # --- Step 4: ATS heuristics ---
        ats_score = compute_ats_score(parsed)

        # --- Step 5: Final score ---
        final_score = compute_final_score(keyword_score, semantic_score, ats_score)

        # --- Step 6: Feedback ---
        suggestions = generate_feedback(parsed, missing_keywords, ats_score)

        logger.info(
            "Analysis complete for %s — final_score=%.1f",
            resume.filename, final_score,
        )

        return AnalysisResponse(
            final_score=final_score,
            keyword_score=keyword_score,
            semantic_score=semantic_score,
            ats_score=ats_score,
            missing_keywords=missing_keywords,
            suggestions=suggestions,
            extracted_data=parsed,
        )

    except ValueError as exc:
        logger.warning("Validation error: %s", exc)
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        logger.exception("Unexpected error during analysis")
        raise HTTPException(status_code=500, detail="Internal analysis error.")

