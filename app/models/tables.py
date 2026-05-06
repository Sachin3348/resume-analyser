"""
tables.py
---------
SQLAlchemy ORM models for resumes, versions, and analyses.
Uses pgvector for embedding storage.
"""

import uuid
from datetime import datetime, timezone

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.models.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ResumeModel(Base):
    __tablename__ = "resumes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    file_name = Column(String(255), nullable=False)
    file_url = Column(String(1024), nullable=True)
    parsed_json = Column(JSONB, nullable=False, default=dict)
    embedding = Column(Vector(384), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    versions = relationship(
        "ResumeVersionModel", back_populates="resume", cascade="all, delete-orphan"
    )
    analyses = relationship(
        "AnalysisModel", back_populates="resume", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Resume id={self.id} file={self.file_name}>"


class ResumeVersionModel(Base):
    __tablename__ = "resume_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resume_id = Column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version_number = Column(Integer, nullable=False)
    parsed_json = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    resume = relationship("ResumeModel", back_populates="versions")

    def __repr__(self) -> str:
        return f"<ResumeVersion resume_id={self.resume_id} v={self.version_number}>"


class AnalysisModel(Base):
    __tablename__ = "analyses"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    resume_id = Column(
        UUID(as_uuid=True),
        ForeignKey("resumes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    job_description = Column(Text, nullable=False)
    keyword_score = Column(Float, nullable=False, default=0.0)
    semantic_score = Column(Float, nullable=False, default=0.0)
    ats_score = Column(Float, nullable=False, default=0.0)
    experience_score = Column(Float, nullable=False, default=0.0)
    skill_coverage_score = Column(Float, nullable=False, default=0.0)
    final_score = Column(Float, nullable=False, default=0.0)
    extra_scores = Column(JSONB, nullable=True, default=dict)
    feedback = Column(JSONB, nullable=True, default=list)
    missing_keywords = Column(JSONB, nullable=True, default=list)
    status = Column(String(20), nullable=False, default="pending")  # pending | processing | completed | failed
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)

    # Relationships
    resume = relationship("ResumeModel", back_populates="analyses")

    def __repr__(self) -> str:
        return f"<Analysis id={self.id} score={self.final_score} status={self.status}>"
