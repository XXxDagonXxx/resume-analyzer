# Brutally Honest AI Resume Analyzer

A polished FastAPI web app that uploads PDF resumes, extracts text, and returns brutally honest AI-driven analysis.

## Overview

This project is built for recruiters, job seekers, and resume coaches who need fast, structured resume feedback. It combines PDF parsing, OpenAI analysis, and a lightweight frontend to deliver:

- PDF resume upload and validation
- Multi-page text extraction with PyMuPDF
- Honest AI feedback on ATS compatibility, readiness, strengths, weaknesses, and missing skills
- Clean, minimal frontend served from the same FastAPI backend

## Features

- **PDF Upload**: Accepts `.pdf` resumes up to 2MB
- **Text Extraction**: Reliable content extraction across resume pages
- **AI Analysis**: Structured JSON feedback from OpenAI
- **Feedback Output**:
  - ATS score (0-100)
  - Job readiness indicator
  - Top strengths and weaknesses
  - Missing skills list
  - Actionable improvement suggestions
  - Brutally honest summary
- **Health check endpoint** for deployment readiness

## Technology Stack

- Python 3.12+
- FastAPI
- Uvicorn
- PyMuPDF
- OpenAI API
- Jinja2 templates
- Vanilla HTML/CSS/JavaScript

## Repository Contents

```text
resume-analyzer/
├── .env                     # Local environment variables (not committed)
├── README.md                # Project documentation
├── requirements.txt         # Python dependencies
├── app/
│   ├── main.py              # FastAPI application entrypoint
│   ├── config.py            # Settings and environment loading
│   ├── models/
│   │   └── __init__.py      # Pydantic request/response schemas
│   ├── routes/
│   │   └── resume.py        # API routes and request handling
│   ├── services/
│   │   ├── pdf_parser.py    # PDF text extraction logic
│   │   └── llm_analyzer.py  # OpenAI resume analysis service
│   ├── utils/
│   │   └── logging_config.py # Logger setup
│   └── static/
│       ├── css/styles.css   # Frontend styling
│       └── js/app.js        # Frontend client behavior
├── templates/
│   └── index.html           # Single-page user interface
└── requirements.txt         # Pin dependencies for reproducible installs
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/resume-analyzer.git
cd resume-analyzer
```

### 2. Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root with the following values:

```env
OPENAI_API_KEY=sk-your-actual-api-key-here
OPENAI_MODEL=gpt-4-turbo-preview
DEBUG=true
APP_NAME="Brutally Honest AI Resume Analyzer"
```

> If you do not have an OpenAI key, request one at https://platform.openai.com/api-keys.

### 5. Start the application

```bash
python app/main.py
```

Or use Uvicorn directly:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Open the app

Visit: `http://localhost:8000`

## API Reference

### POST `/api/upload-resume`

Upload a PDF resume and receive extracted text.

**Request**: `multipart/form-data`
- `file`: PDF file

**Response**:

```json
{
  "filename": "resume.pdf",
  "file_size": 123456,
  "extracted_text": "...",
  "page_count": 2
}
```

### POST `/api/analyze-resume`

Analyze resume text and generate structured feedback.

**Request**: `application/x-www-form-urlencoded`
- `resume_text`: string
- `job_description`: string (optional)

**Response**:

```json
{
  "ats_score": 72,
  "job_readiness": "NO",
  "strengths": [
    "Strong technical skills in Python and FastAPI",
    "Clear career progression",
    "Quantifiable achievements"
  ],
  "weaknesses": [
    "No summary or objective statement",
    "Missing key skills for target role",
    "Inconsistent formatting",
    "No links to portfolio or GitHub",
    "Weak action verbs"
  ],
  "missing_skills": ["Docker", "AWS", "CI/CD"],
  "improvement_suggestions": [
    "Add a professional summary at the top",
    "Include quantifiable metrics for each role",
    "Add a projects section",
    "Include relevant certifications",
    "Fix inconsistent date formatting"
  ],
  "blunt_feedback": "Your resume lacks a strong summary and clear evidence of impact..."
}
```

### GET `/api/health`

Basic health check endpoint.

**Response**:

```json
{
  "status": "healthy",
  "service": "resume-analyzer"
}
```

## Deployment Notes

- Keep `.env` out of source control
- Recommended `.gitignore` entries:
  - `.venv/`
  - `__pycache__/`
  - `.env`
  - `.DS_Store`

## Customization

- Adjust `OPENAI_MODEL` in `.env` to use a different OpenAI model
- Change `max_file_size` or allowed extensions in `app/config.py`
- Extend analysis prompts in `app/services/llm_analyzer.py`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Install dependencies and run the app locally
4. Submit a pull request with a clear summary of changes

## License

Add your preferred license here, or remove this section if you plan to keep the repository private.

```python
max_file_size: int = 5 * 1024 * 1024  # 5MB
```

### Modify Analysis Prompt

Edit `app/services/llm_analyzer.py` - the `SYSTEM_PROMPT` constant.

## Performance

- Target response time: < 7 seconds
- Logging enabled for all requests
- PDF extraction optimized for multi-page resumes

## Security

- File type validation (PDF only)
- File size limit (2MB default)
- Empty file rejection
- Proper HTTP status codes

## License

MIT
