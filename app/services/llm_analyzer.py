"""
LLM-based resume analysis service.
Uses OpenAI GPT to provide brutally honest feedback.
"""
import json
from typing import Optional, Dict, Any
from openai import OpenAI
from app.config import get_settings
from app.utils.logging_config import setup_logging

logger = setup_logging()


class LLMAnalyzer:
    """
    Resume analysis using LLM.

    Provides brutally honest, structured feedback on resumes.
    Modular design allows swapping LLM providers easily.
    """

    # System prompt defines the strict persona
    SYSTEM_PROMPT = """You are a strict, no-nonsense hiring manager who has reviewed thousands of resumes.
You don't sugarcoat anything and give direct, honest feedback.

Analyze the resume provided and return ONLY a valid JSON object with this exact structure:
{
    "ats_score": <integer 0-100>,
    "job_readiness": "YES" or "NO",
    "strengths": [<exactly 3 strengths>],
    "weaknesses": [<exactly 5 weaknesses>],
    "missing_skills": [<list of missing skills>],
    "improvement_suggestions": [<exactly 5 actionable suggestions>],
    "blunt_feedback": "<one paragraph brutally honest summary>"
}

Be specific and actionable. No fluff, no encouragement, just honest assessment."""

    # User prompt template
    USER_PROMPT = """Resume:
{resume_text}

{job_description_section}

Return ONLY the JSON analysis. No other text."""

    def __init__(self):
        """Initialize LLM client with settings."""
        settings = get_settings()

        # Validate API key is present
        if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
            raise ValueError(
                "OpenAI API key not configured. "
                "Please set OPENAI_API_KEY in your .env file or environment."
            )

        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model
        logger.info(f"LLMAnalyzer initialized with model: {self.model}")

    async def analyze(
        self,
        resume_text: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze resume and return structured feedback.

        Args:
            resume_text: Extracted resume text
            job_description: Optional job description to compare against

        Returns:
            Dict with analysis results matching ResumeAnalysisResponse schema

        Raises:
            ValueError: If analysis fails or returns invalid response
        """
        import asyncio

        # Build job description section
        if job_description and job_description.strip():
            jd_section = f"Job Description to compare against:\n{job_description}"
        else:
            jd_section = "No job description provided. Evaluate against general industry standards."

        # Format user prompt
        user_prompt = self.USER_PROMPT.format(
            resume_text=resume_text,
            job_description_section=jd_section
        )

        logger.info("Sending resume for LLM analysis...")

        try:
            # Run blocking API call in thread pool to not block event loop
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.3,
                    max_tokens=2000
                )
            )

            # Extract response content
            content = response.choices[0].message.content.strip()
            logger.info("Received analysis from LLM")

            # Parse JSON from response (handle potential markdown code blocks)
            json_str = self._extract_json(content)
            analysis = json.loads(json_str)

            # Validate required fields
            self._validate_response(analysis)

            logger.info("Resume analysis completed successfully")
            return analysis

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            raise ValueError("LLM returned invalid JSON response")
        except Exception as e:
            logger.error(f"LLM analysis failed: {e}")
            raise ValueError(f"Analysis failed: {str(e)}")

    def _extract_json(self, content: str) -> str:
        """
        Extract JSON from response that may contain markdown code blocks.

        Args:
            content: Raw response content

        Returns:
            Clean JSON string
        """
        # Handle markdown code blocks
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]

        return content.strip()

    def _validate_response(self, analysis: Dict[str, Any]) -> None:
        """
        Validate analysis response has all required fields.

        Args:
            analysis: Parsed analysis dictionary

        Raises:
            ValueError: If required fields are missing
        """
        required_fields = [
            "ats_score", "job_readiness", "strengths",
            "weaknesses", "missing_skills",
            "improvement_suggestions", "blunt_feedback"
        ]

        missing = [f for f in required_fields if f not in analysis]
        if missing:
            raise ValueError(f"LLM response missing required fields: {missing}")

        # Validate types
        if not isinstance(analysis["ats_score"], int) or not (0 <= analysis["ats_score"] <= 100):
            raise ValueError("ats_score must be an integer between 0 and 100")

        if analysis["job_readiness"] not in ["YES", "NO"]:
            raise ValueError("job_readiness must be 'YES' or 'NO'")
