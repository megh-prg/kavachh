FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

RUN useradd --create-home kavach
USER kavach

EXPOSE 8000

# API + Telegram webhook (set PUBLIC_URL). For local polling instead: python -m kavach.bot
CMD ["sh", "-c", "uvicorn kavach.api:app --host 0.0.0.0 --port $PORT"]
