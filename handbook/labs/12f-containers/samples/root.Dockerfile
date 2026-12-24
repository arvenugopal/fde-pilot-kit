# Switches to a user and then back to root.
FROM python:3.12-slim
USER 10001
RUN echo "hello"
USER root
HEALTHCHECK CMD python -c "print('ok')"
CMD ["python", "-c", "print('hi')"]
