import logging
from fastapi import FastAPI
from app.routes import analyze
from app.routes import resumes, analysis, rewrite

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title="Resume ATS Analyzer",
    version="2.0.0",
    description="Production-grade resume analysis and optimization platform.",
)

# Phase 1
app.include_router(analyze.router, prefix="/api/v1")

# Phase 2
app.include_router(resumes.router, prefix="/api/v2")
app.include_router(analysis.router, prefix="/api/v2")
app.include_router(rewrite.router, prefix="/api/v2")


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "2.0.0"}

