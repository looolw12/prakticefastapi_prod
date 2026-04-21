[Практический ноутбук](practice_fastapi_ocr_queue.ipynb)

# FastAPI OCR Queue Demo

Проект по теме фоновой обработки документов в `FastAPI`.


- `app/` — сам проект с API, задачами и конфигурацией.

## Структура проекта

```text
app/
  __init__.py
  config.py
  celery_app.py
  schemas.py
  tasks.py
  main.py
storage/
  uploads/
requirements.txt
.env.example
```

## Быстрый старт

1. Создайте виртуальное окружение.
2. Установите зависимости.
3. Убедитесь, что `Redis` запущен локально на `localhost:6379`.
4. Запустите API и воркер.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
celery -A app.celery_app.celery_app worker --loglevel=info --pool=solo
```

После запуска откройте `http://127.0.0.1:8000/docs`.

## Режимы OCR

- `USE_FAKE_OCR=1` — учебный режим без настоящего OCR;
- `USE_FAKE_OCR=0` — попытка использовать `pytesseract`.

Для реального OCR дополнительно нужен установленный системный `Tesseract`.
