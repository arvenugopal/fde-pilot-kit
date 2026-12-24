# syntax=docker/dockerfile:1
# Policy assistant image. Build from the repo root:
#   docker build -t policy-assistant:0.1.0 handbook/labs/12f-containers
# For production, pin the base image by digest as well, for example
#   FROM python:3.12-slim@sha256:<digest> (see the chapter).

# ---- stage 1: install the Python packages ----
FROM python:3.12-slim AS build
WORKDIR /build
COPY app/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---- stage 2: the small runtime image ----
FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MAX_BODY_BYTES=4096
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
COPY --from=build /install /usr/local
WORKDIR /app
COPY --chown=10001:10001 app/main.py .
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", \
    "import urllib.request as u;u.urlopen('http://127.0.0.1:8080/healthz')"]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
