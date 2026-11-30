

# Loads your Groq API key.
# Initializes the Groq client.
# Defines the model.
# Defines the absolute path to your resume.
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env file")


MODEL = "openai/gpt-oss-20b"

client = Groq(api_key=API_KEY)

RESUME_PATH = BASE_DIR / "data" / "my_resume.pdf"
