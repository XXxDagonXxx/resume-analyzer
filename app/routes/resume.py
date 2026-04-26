"""
Resume upload and analysis endpoints.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse
from typing import Optional
import time

from app.config import get_settings
from app.models import ResumeAnalysisRequest, ResumeAnalysisResponse, UploadResponse
from app.services.pdf_parser import PDFParser
from app.services.llm_analyzer import LLMAnalyzer
from app.utils.logging_config import setup_logging

logger = setup_logging()

router = APIRouter(prefix="/api", tags=["resume"])
settings = get_settings()


@router.post("/upload-resume", response_model=UploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a PDF resume and extract text.

    Validates file type, size, and extracts text content.
    Used for testing PDF extraction.
    """
    start_time = time.time()
    logger.info(f"Received file upload: {file.filename}")

    # Validate file extension
    file_ext = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if file_ext not in settings.allowed_extensions:
        logger.warning(f"Rejected file with invalid extension: {file_ext}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Only PDF allowed (got: {file_ext})"
        )

    # Read file content
    content = await file.read()
    file_size = len(content)

    # Validate file size
    if file_size > settings.max_file_size:
        logger.warning(f"Rejected file exceeding size limit: {file_size} bytes")
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {settings.max_file_size // (1024*1024)}MB"
        )

    if file_size == 0:
        logger.warning("Rejected empty file")
        raise HTTPException(status_code=400, detail="Empty file")

    # Extract text from PDF
    try:
        extracted_text, page_count = PDFParser.extract_text(content)
        elapsed = time.time() - start_time
        logger.info(f"Text extraction completed in {elapsed:.2f}s ({page_count} pages)")

        return UploadResponse(
            filename=file.filename,
            file_size=file_size,
            extracted_text=extracted_text,
            page_count=page_count
        )

    except ValueError as e:
        logger.error(f"PDF extraction failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze-resume", response_model=ResumeAnalysisResponse)
async def analyze_resume(
    resume_text: str = Form(...),
    job_description: Optional[str] = Form(None)
):
    """
    Analyze resume text and return structured feedback.

    Returns ATS score, strengths, weaknesses, missing skills,
    improvement suggestions, and brutally honest feedback.
    """
    start_time = time.time()
    logger.info("Starting resume analysis...")

    # Validate resume text
    if not resume_text or not resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text is empty")

    if len(resume_text.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Resume text too short. Please upload a valid resume."
        )

    # Analyze with LLM
    try:
        analyzer = LLMAnalyzer()
        analysis = await analyzer.analyze(
            resume_text=resume_text,
            job_description=job_description
        )

        elapsed = time.time() - start_time
        logger.info(f"Resume analysis completed in {elapsed:.2f}s")

        # Performance check
        if elapsed > 7:
            logger.warning(f"Analysis took {elapsed:.2f}s (target: <7s)")

        return ResumeAnalysisResponse(**analysis)

    except ValueError as e:
        logger.error(f"Analysis validation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis failed with error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Analysis service temporarily unavailable"
        )


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "resume-analyzer"}
