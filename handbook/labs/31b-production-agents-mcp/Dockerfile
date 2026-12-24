# Helpdesk agent API. Build from this folder:
#   docker build -t tanjong-agent:1.0.0 handbook/labs/31b-production-agents-mcp
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
 && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim AS runtime
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGENT_DATA_DIR=/app/data
RUN groupadd --gid 10001 app \
 && useradd --uid 10001 --gid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY --chown=10001:10001 service/ ./service/
COPY --chown=10001:10001 data/ ./data/
COPY --chown=10001:10001 mcp_stdio.py ./
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; urllib.request.urlopen('http://127.0.0.1:8080/healthz', timeout=2); sys.exit(0)"
CMD ["uvicorn", "--factory", "service.app:create_app", \
     "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
