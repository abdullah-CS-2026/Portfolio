import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

KNOWLEDGE_DIR = BASE_DIR / "knowledge"