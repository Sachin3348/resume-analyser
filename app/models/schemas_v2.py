"""
schemas_v2.py
-------------
Pydantic models for Phase 2 API request/response contracts.
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Resume schemas
# ---------------------------------------------------------------------------


class ResumeUploadResponse(BaseModel):
    id: uuid.UUID
    file_name: str
    skills: list[str] = []
    experience_count: int = 0
    created_at: datetime


class ResumeInsight(BaseModel):
    resume_id: uuid.UUID
    file_name: str
    total_analyses: int = 0
    score_history: list[dict] = []
    top_missing_skills: list[str] = []
    suggestions: list[str] = []


# ---------------------------------------------------------------------------
# Analysis schemas
# ---------------------------------------------------------------------------


class AnalyzeRequest(BaseModel):
    resume_id: uuid.UUID
    job_description: str = Field(..., min_length=20)


class AnalyzeResponse(BaseModel):
    analysis_id: uuid.UUID
    status: str = "pending"
    message: str = "Analysis queued for processing."


class AnalysisResult(BaseModel):
    id: uuid.UUID
    resume_id: uuid.UUID
    status: str
    final_score: float = 0.0
    keyword_score: float = 0.0
    semantic_score: float = 0.0
    ats_score: float = 0.0
    experience_score: float = 0.0
    skill_coverage_score: float = 0.0
    extra_scores: dict = {}
    missing_keywords: list[str] = []
    feedback: list[str] = []
    created_at: datetime


# ---------------------------------------------------------------------------
# Rewrite schemas
# ---------------------------------------------------------------------------


class RewriteBulletRequest(BaseModel):
    bullet: str = Field(..., min_length=5, max_length=500)
    job_description: str = Field(..., min_length=20)


class RewriteBulletResponse(BaseModel):
    original: str
    rewritten: str
    improvements: list[str] = []
