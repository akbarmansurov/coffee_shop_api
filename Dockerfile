FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY celery_tasks ./celery_tasks
COPY loggers ./loggers

CMD ["gunicorn", "src.main:app", "-k", "unicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8001", "--workers", "8", "--timeout", "60"]
