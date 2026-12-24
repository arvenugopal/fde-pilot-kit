# A Dockerfile with common mistakes. The linter must find them all.
FROM python:latest
ENV OPENAI_API_KEY=sk-not-a-real-key-123456
ARG HF_TOKEN
RUN apt-get update && apt-get install -y curl build-essential
ADD https://example.com/model.bin /models/model.bin
COPY . /app
WORKDIR /app
RUN pip install -r app/requirements.txt
CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
