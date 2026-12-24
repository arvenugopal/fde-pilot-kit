# Track 4: llm-gateway. Build from this folder:
#   docker build -t llm-gateway:1.0.0 .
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
COPY service/ service/
USER 10001
EXPOSE 8080
# Teams, routes and prompts come from a mounted ConfigMap in k8s.
ENV GATEWAY_CONFIG=/app/service/gateway.yaml
CMD ["uvicorn", "--factory", "service.app:create_app_from_env", \
     "--host", "0.0.0.0", "--port", "8080", "--workers", "1", \
     "--no-access-log"]
