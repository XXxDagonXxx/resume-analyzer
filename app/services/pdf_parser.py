"""
PDF parsing service using PyMuPDF (fitz).
Extracts clean text from PDF resumes.
"""
import fitz  # PyMuPDF
from typing import Tuple
from app.utils.logging_config import setup_logging

logger = setup_logging()


class PDFParser:
    """
    PDF text extraction service.

    Handles multi-page resumes and returns clean, structured text.
    """

    @staticmethod
    def extract_text(pdf_bytes: bytes) -> Tuple[str, int]:
        """
        Extract text content from PDF bytes.

        Args:
            pdf_bytes: Raw PDF file bytes

        Returns:
            Tuple of (extracted_text, page_count)

        Raises:
            ValueError: If PDF is invalid or empty
        """
        try:
            # Open PDF from bytes
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")

            # Extract text from all pages
            pages = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text("text", sort=True)
                if text.strip():
                    pages.append(text.strip())

            doc.close()

            if not pages:
                raise ValueError("PDF contains no extractable text")

            # Join pages with clear separators
            extracted_text = "\n\n--- PAGE BREAK ---\n\n".join(pages)
            page_count = len(pages)

            logger.info(f"Successfully extracted text from {page_count} page(s)")
            return extracted_text, page_count

        except fitz.FileDataError as e:
            logger.error(f"Invalid PDF file: {e}")
            raise ValueError("Invalid or corrupted PDF file")
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
