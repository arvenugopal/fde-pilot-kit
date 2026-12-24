# Track 3: ticket-tagger. Build from this folder AFTER `demo.py`,
# so that artifacts/models/ exists:
#   docker build -t ticket-tagger:1.0.0 .
# Stage 1 installs the packages. Stage 2 copies only what runs.
FROM python:3.12-slim AS build
WORKDIR /src
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --gid 10001 app \
 && useradd --uid 10001 --gid 10001 --no-create-home app
WORKDIR /app
COPY --from=build /install /usr/local
COPY pipeline/ pipeline/
COPY artifacts/models/ artifacts/models/
COPY artifacts/registry.json artifacts/registry.json
USER 10001
EXPOSE 8080
ENV TICKET_REGISTRY=/app/artifacts/registry.json
CMD ["uvicorn", "--factory", "pipeline.serve:create_app_from_env", \
     "--host", "0.0.0.0", "--port", "8080", "--no-access-log"]
