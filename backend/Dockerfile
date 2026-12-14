FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY scripts ./scripts
COPY data ./data
RUN mkdir -p /app/models /app/data/historical
EXPOSE 8000
CMD ["sh", "-c", "python scripts/train_model.py && uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]
