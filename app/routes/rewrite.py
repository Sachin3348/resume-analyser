"""
rewrite.py
----------
API route for bullet point rewriting.
"""

import logging

from fastapi import APIRouter

from app.models.schemas_v2 import RewriteBulletRequest, RewriteBulletResponse
from app.services.rewrite_service import rewrite_bullet

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rewrite", tags=["rewrite"])


@router.post("-bullet", response_model=RewriteBulletResponse)
async def rewrite_bullet_endpoint(request: RewriteBulletRequest):
    """
    Rewrite a resume bullet point with stronger language,
    action verbs, and alignment to the job description.
    """
    result = rewrite_bullet(request.bullet, request.job_description)

    return RewriteBulletResponse(
        original=result["original"],
        rewritten=result["rewritten"],
        improvements=result["improvements"],
    )
