# Builds the toolkit from this checkout and bakes in one pilot folder.
#   docker build -t fde-demo .                                     # the worked demo
#   docker build -t my-pilot --build-arg PILOT=path/to/pilot .     # your own pilot
FROM python:3.12-slim AS build
WORKDIR /src
COPY pyproject.toml README.md LICENSE NOTICE ./
COPY src ./src
COPY deploy ./deploy
RUN pip wheel --no-cache-dir --wheel-dir /wheels ".[serve]"

FROM python:3.12-slim
ARG PILOT=examples/hr-policy-assistant
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FDE_AUDIT_LOG=stdout
COPY --from=build /wheels /wheels
RUN pip install --no-cache-dir /wheels/*.whl && rm -rf /wheels && useradd --uid 10001 --create-home app
WORKDIR /app
COPY --chown=app:app ${PILOT} /app/pilot
USER app
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/healthz')"
CMD ["fde", "serve", "/app/pilot", "--host", "0.0.0.0", "--port", "8080"]
