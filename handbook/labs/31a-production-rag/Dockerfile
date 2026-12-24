# Production RAG service. Build from this folder:
#   docker build -t kelapa-rag:1.0.0 handbook/labs/31a-production-rag
# Stage 1 builds the virtual environment. Stage 2 only copies it.
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim AS runtime
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    RAG_CORPUS_DIR=/app/data/corpus
RUN groupadd --gid 10001 app \
 && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY --chown=10001:10001 service/ ./service/
COPY --chown=10001:10001 data/ ./data/
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2); sys.exit(0)"
CMD ["uvicorn", "--factory", "service.app:create_app", \
     "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
