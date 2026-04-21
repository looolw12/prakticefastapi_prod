import os
from pathlib import Path


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
USE_FAKE_OCR = os.getenv("USE_FAKE_OCR", "1") == "1"
TESSERACT_LANG = os.getenv("TESSERACT_LANG", "rus+eng")

UPLOAD_DIR = Path("storage/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
