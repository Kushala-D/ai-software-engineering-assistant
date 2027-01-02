import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

GEMINI_MODEL = "gemini-3.5-flash-lite"

ALLOWED_REPOSITORY_ROOT = Path(
    os.getenv("ALLOWED_REPOSITORY_ROOT", str(Path.cwd()))
).resolve()

if not GOOGLE_API_KEY:
    print("Warning: GOOGLE_API_KEY is not configured.")