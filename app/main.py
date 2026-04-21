import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.celery_app import celery_app
from app.config import UPLOAD_DIR
from app.schemas import SubmitScanResponse, TaskResultResponse, TaskStatusResponse
from app.tasks import process_document


app = FastAPI(
    title="FastAPI OCR Queue Demo",
    description="Учебный сервис с очередью задач и фоновым OCR.",
    version="1.0.0",
)


def save_upload(file: UploadFile, task_id: str) -> Path:
    original_name = Path(file.filename or "document.bin").name
    destination = UPLOAD_DIR / f"{task_id}_{original_name}"

    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return destination


def build_detail_for_state(state: str) -> str:
    descriptions = {
        "PENDING": "Задача поставлена в очередь и ждет воркер.",
        "STARTED": "Воркер начал выполнять задачу.",
        "PROGRESS": "Задача находится в промежуточном состоянии.",
        "SUCCESS": "Обработка документа завершена.",
        "FAILURE": "Задача завершилась с ошибкой.",
        "RETRY": "Celery будет повторно выполнять задачу.",
    }
    return descriptions.get(state, "Неизвестное состояние задачи.")


@app.get("/")
def read_root() -> dict:
    return {
        "service": "FastAPI OCR Queue Demo",
        "submit_endpoint": "/documents/scan",
        "status_endpoint": "/tasks/{task_id}",
        "result_endpoint": "/tasks/{task_id}/result",
    }


@app.post("/documents/scan", response_model=SubmitScanResponse, status_code=202)
async def scan_document(file: UploadFile = File(...)) -> SubmitScanResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Нужно передать файл.")

    task_id = uuid4().hex
    saved_path = save_upload(file, task_id)
    await file.close()

    process_document.apply_async(
        args=[str(saved_path), file.filename, file.content_type],
        task_id=task_id,
    )

    return SubmitScanResponse(
        task_id=task_id,
        status_url=f"/tasks/{task_id}",
        result_url=f"/tasks/{task_id}/result",
        message="Файл принят и отправлен в очередь.",
    )


@app.get("/tasks/{task_id}", response_model=TaskStatusResponse)
def get_task_status(task_id: str) -> TaskStatusResponse:
    task_result = celery_app.AsyncResult(task_id)
    meta = task_result.info if isinstance(task_result.info, dict) else None

    return TaskStatusResponse(
        task_id=task_id,
        status=task_result.state,
        ready=task_result.ready(),
        detail=build_detail_for_state(task_result.state),
        meta=meta,
    )


@app.get("/tasks/{task_id}/result", response_model=TaskResultResponse)
def get_task_result(task_id: str) -> TaskResultResponse:
    task_result = celery_app.AsyncResult(task_id)

    if task_result.state == "SUCCESS":
        payload = task_result.result if isinstance(task_result.result, dict) else {}
        return TaskResultResponse(
            task_id=task_id,
            status=task_result.state,
            ready=True,
            text=payload.get("text"),
            original_filename=payload.get("original_filename"),
            content_type=payload.get("content_type"),
            pages=payload.get("pages"),
            processed_at=payload.get("processed_at"),
        )

    if task_result.state == "FAILURE":
        return TaskResultResponse(
            task_id=task_id,
            status=task_result.state,
            ready=True,
            error=str(task_result.result),
        )

    return TaskResultResponse(
        task_id=task_id,
        status=task_result.state,
        ready=False,
        error="Результат еще не готов.",
    )
