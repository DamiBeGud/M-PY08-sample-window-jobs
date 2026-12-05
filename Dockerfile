FROM python:3.12-slim-bookworm AS prepared
WORKDIR /app
COPY . .
RUN ["python", "-m", "pip", "install", "-r", "requirements.txt"]
FROM prepared AS test
RUN ["python", "-m", "pytest"]
FROM prepared AS runtime
USER 10001:10001
EXPOSE 8208
ENTRYPOINT []
CMD ["uvicorn", "sample_window_jobs.app:app", "--host", "0.0.0.0", "--port", "8208"]
