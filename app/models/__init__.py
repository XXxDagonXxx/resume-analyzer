"""Data models for the resume analyzer."""

from pydantic import BaseModel, Field
from typing import List, Optional


class ResumeAnalysisRequest(BaseModel):
    """Request model for resume analysis."""
    resume_text: str = Field(..., min_length=1, description="Extracted resume text")
    job_description: Optional[str] = Field(None, description="Optional job description")


class ResumeAnalysisResponse(BaseModel):
    """Response model for resume analysis."""
    ats_score: int = Field(..., ge=0, le=100, description="ATS compatibility score 0-100")
    job_readiness: str = Field(..., description="YES or NO")
    strengths: List[str] = Field(..., description="Top 3 strengths")
    weaknesses: List[str] = Field(..., description="Top 5 weaknesses")
    missing_skills: List[str] = Field(..., description="Missing skills")
    improvement_suggestions: List[str] = Field(..., description="Actionable suggestions")
    blunt_feedback: str = Field(..., description="Brutally honest summary")


class UploadResponse(BaseModel):
    """Response model for file upload."""
    filename: str
    file_size: int
    extracted_text: str
    page_count: int
