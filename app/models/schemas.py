from pydantic import BaseModel


class ParsedResume(BaseModel):
    skills: list[str] = []
    experience: list[str] = []
    education: list[str] = []
    projects: list[str] = []
    raw_text: str = ""


class AnalysisResponse(BaseModel):
    final_score: float
    keyword_score: float
    semantic_score: float
    ats_score: float
    missing_keywords: list[str] = []
    suggestions: list[str] = []
    extracted_data: ParsedResume
