"""PDF parsing utilities for resume analyzer MVP."""

from __future__ import annotations

import logging
from io import BytesIO

import PyPDF2

logger = logging.getLogger(__name__)


class PDFExtractionError(ValueError):
    """Raised when resume text cannot be extracted from uploaded PDF."""


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract text from an uploaded PDF payload.

    Raises:
        PDFExtractionError: If file is invalid, unreadable, or yields no text.
    """
    if not file_bytes:
        raise PDFExtractionError("Uploaded file is empty.")

    try:
        reader = PyPDF2.PdfReader(BytesIO(file_bytes))
    except Exception as exc:  # library raises heterogeneous parser exceptions
        logger.exception("Failed to parse PDF payload")
        raise PDFExtractionError("Invalid or corrupted PDF file.") from exc

    pages_text: list[str] = []
    for idx, page in enumerate(reader.pages):
        try:
            pages_text.append(page.extract_text() or "")
        except Exception as exc:
            logger.warning("Failed to extract text from page %s: %s", idx, exc)

    full_text = " ".join("\n".join(pages_text).split())
    if not full_text:
        raise PDFExtractionError(
            "No readable text found in PDF. If this is a scanned resume, run OCR first."
        )

    return full_text
