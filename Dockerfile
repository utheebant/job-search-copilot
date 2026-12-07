FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8001

WORKDIR /app

RUN groupadd --system --gid 10002 copilot \
    && useradd --system --uid 10002 --gid copilot --create-home copilot

COPY pyproject.toml ./
COPY src/ ./src/
RUN pip install --no-cache-dir .

USER copilot
EXPOSE 8001

CMD ["sh", "-c", "exec uvicorn job_search_copilot.main:app --host 0.0.0.0 --port ${PORT:-8001} --app-dir src"]
