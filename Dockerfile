FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# Run as a non-root user
RUN useradd --create-home kavach
USER kavach

# Default: the Telegram bot. For the API instead:
#   docker run -p 8000:8000 --env-file .env kavach uvicorn kavach.api:app --host 0.0.0.0 --port 8000
CMD ["python", "-m", "kavach.bot"]
