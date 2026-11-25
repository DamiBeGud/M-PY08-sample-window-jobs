# Sample Window Jobs

An internal API that processes contiguous sample-window sums in a separate Celery worker. Install with `python -m pip install -r requirements.txt` and test with `python -m pytest`. Start `uvicorn sample_window_jobs.app:app --host 0.0.0.0 --port 8208`.

The web and worker require `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` and the same run-specific `QUEUE_NAMESPACE`. Start the worker with `celery -A sample_window_jobs.worker:celery worker --loglevel=warning --concurrency=1`.

`GET /health/live` checks the HTTP process. `GET /ready` checks broker and result service access. `POST /jobs` queues `reference`, `samples` and `width`. `GET /jobs/{job_id}` returns the state and successful correlated result, with `reference`, `sums` and `maximum`.

AI-assisted benchmark source. Unit tests exercise the algorithm and invalid requests independently of the broker. Check actual job processing with an assigned broker and worker.
