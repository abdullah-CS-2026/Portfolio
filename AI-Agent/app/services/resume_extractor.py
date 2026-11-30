
#  Extract the PDF and Docx details from Resume file and return the text content.

from pathlib import Path

import pymupdf
from docx import Document


def extract_resume_text(file_path: Path) -> str:

    if not file_path.exists():
        raise FileNotFoundError(
            f"Resume file not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    text = ""

    # PDF extraction
    if extension == ".pdf":

        with pymupdf.open(file_path) as pdf:

            for page in pdf:
                text += page.get_text() + "\n"

    # DOCX extraction
    elif extension == ".docx":

        document = Document(file_path)

        # Extract paragraphs
        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        # Extract tables
        for table in document.tables:

            for row in table.rows:

                text += " | ".join(
                    cell.text for cell in row.cells
                ) + "\n"

    else:

        raise ValueError(
            "Only PDF and DOCX files are supported."
        )

    if not text.strip():

        raise ValueError(
            "No readable text found in the resume."
        )

    return text
