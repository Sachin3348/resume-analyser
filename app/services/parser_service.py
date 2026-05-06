"""
parser_service.py
-----------------
Extracts text from PDF/DOCX files and uses spaCy NLP to structure
the resume into sections: skills, experience, education, projects.
"""

import logging
import re
from io import BytesIO
from typing import BinaryIO

import fitz  # PyMuPDF
import spacy
from docx import Document

from app.config import settings
from app.models.schemas import ParsedResume
from app.utils.text import clean_text

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# spaCy model (loaded once at module level)
# ---------------------------------------------------------------------------
_nlp = None


def _get_nlp():
    """Lazy-load spaCy model to avoid slow import at startup."""
    global _nlp
    if _nlp is None:
        logger.info("Loading spaCy model: %s", settings.spacy_model)
        _nlp = spacy.load(settings.spacy_model)
    return _nlp


# ---------------------------------------------------------------------------
# Section header patterns (case-insensitive)
# ---------------------------------------------------------------------------
SECTION_PATTERNS: dict[str, re.Pattern] = {
    "skills": re.compile(
        r"^(technical\s+)?skills|competenc|technologies|tools", re.IGNORECASE
    ),
    "experience": re.compile(
        r"^(work\s+)?experience|employment|professional\s+history", re.IGNORECASE
    ),
    "education": re.compile(
        r"^education|academic|qualification", re.IGNORECASE
    ),
    "projects": re.compile(
        r"^projects|portfolio|personal\s+projects", re.IGNORECASE
    ),
}


# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------


async def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF using PyMuPDF."""
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages: list[str] = []
        for page in doc:
            pages.append(page.get_text("text"))
        doc.close()
        raw = "\n".join(pages)
        return clean_text(raw)
    except Exception as exc:
        logger.error("PDF extraction failed: %s", exc)
        raise ValueError(f"Could not parse PDF: {exc}") from exc


async def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract all text from a DOCX using python-docx."""
    try:
        doc = Document(BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        raw = "\n".join(paragraphs)
        return clean_text(raw)
    except Exception as exc:
        logger.error("DOCX extraction failed: %s", exc)
        raise ValueError(f"Could not parse DOCX: {exc}") from exc


async def extract_text(file_bytes: bytes, filename: str) -> str:
    """Route to correct extractor based on file extension."""
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        return await extract_text_from_pdf(file_bytes)
    elif ext in ("docx", "doc"):
        return await extract_text_from_docx(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: .{ext}")


# ---------------------------------------------------------------------------
# Section splitting
# ---------------------------------------------------------------------------


def _split_into_sections(text: str) -> dict[str, list[str]]:
    """
    Split resume text into labelled sections based on header detection.
    Returns dict mapping section name -> list of lines belonging to it.
    """
    lines = text.split("\n")
    sections: dict[str, list[str]] = {
        "skills": [],
        "experience": [],
        "education": [],
        "projects": [],
        "_other": [],
    }
    current_section = "_other"

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Check if line is a section header
        matched = False
        for section_name, pattern in SECTION_PATTERNS.items():
            if pattern.search(stripped) and len(stripped) < 60:
                current_section = section_name
                matched = True
                break

        if not matched:
            sections[current_section].append(stripped)

    return sections


# ---------------------------------------------------------------------------
# NLP entity extraction
# ---------------------------------------------------------------------------

KNOWN_SKILLS = {
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
    "react", "angular", "vue", "node.js", "express", "django", "flask",
    "fastapi", "spring", "docker", "kubernetes", "aws", "azure", "gcp",
    "sql", "nosql", "mongodb", "postgresql", "redis", "git", "ci/cd",
    "machine learning", "deep learning", "nlp", "tensorflow", "pytorch",
    "pandas", "numpy", "scikit-learn", "html", "css", "graphql", "rest",
    "linux", "agile", "scrum", "jira", "figma", "terraform", "jenkins",
    "kafka", "rabbitmq", "elasticsearch", "spark", "hadoop", "airflow",
    "nextjs", "svelte", "tailwind", "sass", "webpack", "vite",
}


def _extract_skills_nlp(text: str, section_lines: list[str]) -> list[str]:
    """Extract skills using spaCy NER + keyword matching."""
    nlp = _get_nlp()
    skills: set[str] = set()

    # 1. From the skills section (comma/pipe/bullet separated)
    for line in section_lines:
        tokens = re.split(r"[,|•·;\t]", line)
        for tok in tokens:
            tok_clean = tok.strip().lower()
            if tok_clean in KNOWN_SKILLS:
                skills.add(tok_clean)

    # 2. Scan full text for known skills
    text_lower = text.lower()
    for skill in KNOWN_SKILLS:
        if re.search(r"\b" + re.escape(skill) + r"\b", text_lower):
            skills.add(skill)

    # 3. spaCy NER for technology/product entities
    doc = nlp(text[:5000])  # limit for performance
    for ent in doc.ents:
        if ent.label_ in ("ORG", "PRODUCT") and len(ent.text) < 30:
            if ent.text.lower() in KNOWN_SKILLS:
                skills.add(ent.text.lower())

    return sorted(skills)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


async def parse_resume(file_bytes: bytes, filename: str) -> ParsedResume:
    """
    Full parsing pipeline:
    1. Extract raw text
    2. Split into sections
    3. NLP extraction for skills
    4. Return structured ParsedResume
    """
    logger.info("Parsing resume: %s", filename)

    raw_text = await extract_text(file_bytes, filename)
    if not raw_text or len(raw_text) < 50:
        raise ValueError("Resume text is too short or empty.")

    sections = _split_into_sections(raw_text)
    skills = _extract_skills_nlp(raw_text, sections["skills"])

    return ParsedResume(
        skills=skills,
        experience=sections["experience"],
        education=sections["education"],
        projects=sections["projects"],
        raw_text=raw_text,
    )
