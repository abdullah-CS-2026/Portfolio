from pathlib import Path

import pymupdf
import numpy as np
from docx import Document
from sklearn.feature_extraction.text import TfidfVectorizer

from app.config import KNOWLEDGE_DIR

chunks = []
vectorizer = TfidfVectorizer(stop_words="english")
document_vectors = None


def extract_text(file_path: Path):

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        with pymupdf.open(file_path) as pdf:
            return "\n".join(page.get_text() for page in pdf)

    if extension == ".docx":
        doc = Document(file_path)

        paragraphs = [p.text for p in doc.paragraphs]
        tables = [
            " ".join(cell.text for row in table.rows for cell in row.cells)
            for table in doc.tables
        ]

        return "\n".join(paragraphs + tables)

    if extension in [".txt", ".md"]:
        return file_path.read_text(encoding="utf-8")

    return ""


def split_text(text, chunk_size=200, overlap=40):

    words = text.split()
    result = []

    for start in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[start:start + chunk_size])

        if chunk:
            result.append(chunk)

    return result


def load_knowledge():

    global chunks, document_vectors

    chunks = []

    for file_path in KNOWLEDGE_DIR.rglob("*"):

        if file_path.suffix.lower() not in [".pdf", ".docx", ".txt", ".md"]:
            continue

        text = extract_text(file_path)

        for chunk in split_text(text):
            chunks.append({
                "text": chunk,
                "source": file_path.name
            })

    if chunks:
        document_vectors = vectorizer.fit_transform(
            [chunk["text"] for chunk in chunks]
        )
    else:
        document_vectors = None

    print(f"Loaded {len(chunks)} knowledge chunks.")


def search_knowledge(question, top_k=4):

    if not chunks or document_vectors is None:
        return []

    question_vector = vectorizer.transform([question])

    scores = (document_vectors @ question_vector.T).toarray().flatten()

    best_indices = np.argsort(scores)[::-1][:top_k]

    return [
        chunks[index]
        for index in best_indices
        if scores[index] > 0
    ]