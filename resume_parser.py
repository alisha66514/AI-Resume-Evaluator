"""
resume_parser.py
Extracts raw text from an uploaded resume file (PDF or DOCX).
"""

import os
from PyPDF2 import PdfReader
from docx import Document


class UnsupportedFileType(Exception):
    """Raised when the uploaded file isn't a PDF or DOCX."""
    pass


def extract_text(filepath: str) -> str:
    """
    Reads a resume file from disk and returns its plain text content.
    Supports .pdf and .docx. Raises UnsupportedFileType otherwise.
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        return _extract_from_pdf(filepath)
    elif ext == ".docx":
        return _extract_from_docx(filepath)
    else:
        raise UnsupportedFileType(f"'{ext}' files aren't supported. Upload a PDF or DOCX.")


def _extract_from_pdf(filepath: str) -> str:
    reader = PdfReader(filepath)
    pages_text = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages_text.append(text)
    return "\n".join(pages_text).strip()


def _extract_from_docx(filepath: str) -> str:
    doc = Document(filepath)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]

    # Tables often hold skills/experience in resumes built from templates
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text.strip())

    return "\n".join(paragraphs).strip()