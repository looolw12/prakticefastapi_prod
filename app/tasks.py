import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

from app.celery_app import celery_app
from app.config import TESSERACT_LANG, USE_FAKE_OCR


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def run_fake_ocr(document_path: Path) -> str:
    raw_bytes = document_path.read_bytes()
    preview = raw_bytes[:120].decode("utf-8", errors="ignore").strip()
    digest = hashlib.sha256(raw_bytes).hexdigest()[:16]

    if not preview:
        preview = "Учебный OCR не нашел читаемый текст в первых байтах файла."

    return (
        "FAKE OCR RESULT\n"
        f"file={document_path.name}\n"
        f"bytes={len(raw_bytes)}\n"
        f"sha256_prefix={digest}\n"
        f"preview={preview}"
    )


def run_real_ocr(document_path: Path) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Для реального OCR нужны пакеты pillow и pytesseract."
        ) from exc

    if document_path.suffix.lower() not in IMAGE_EXTENSIONS:
        raise RuntimeError(
            "Учебный пример реального OCR поддерживает только PNG, JPG и JPEG."
        )

    image = Image.open(document_path)
    return pytesseract.image_to_string(image, lang=TESSERACT_LANG)


def extract_text_from_document(document_path: Path) -> str:
    if USE_FAKE_OCR:
        return run_fake_ocr(document_path)

    return run_real_ocr(document_path)


@celery_app.task(bind=True, name="app.tasks.process_document")
def process_document(
    self,
    file_path: str,
    original_filename: str,
    content_type: str | None = None,
) -> dict:
    document_path = Path(file_path)

    if not document_path.exists():
        raise FileNotFoundError(f"Файл {document_path} не найден.")

    self.update_state(
        state="PROGRESS",
        meta={"stage": "loading_file", "detail": "Воркер читает файл."},
    )
    time.sleep(1)

    self.update_state(
        state="PROGRESS",
        meta={"stage": "extracting_text", "detail": "Воркер извлекает текст."},
    )
    time.sleep(1)

    extracted_text = extract_text_from_document(document_path)

    self.update_state(
        state="PROGRESS",
        meta={"stage": "building_response", "detail": "Воркер собирает ответ."},
    )
    time.sleep(1)

    return {
        "text": extracted_text,
        "original_filename": original_filename,
        "content_type": content_type,
        "pages": 1,
        "processed_at": datetime.now(timezone.utc).isoformat(),
    }
