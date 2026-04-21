from typing import Any

from pydantic import BaseModel, Field


class SubmitScanResponse(BaseModel):
    task_id: str = Field(..., description="Идентификатор фоновой задачи.")
    status_url: str = Field(..., description="URL для проверки статуса задачи.")
    result_url: str = Field(..., description="URL для получения результата.")
    message: str = Field(..., description="Пояснение для клиента.")


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    ready: bool
    detail: str
    meta: dict[str, Any] | None = None


class TaskResultResponse(BaseModel):
    task_id: str
    status: str
    ready: bool
    text: str | None = None
    original_filename: str | None = None
    content_type: str | None = None
    pages: int | None = None
    processed_at: str | None = None
    error: str | None = None
