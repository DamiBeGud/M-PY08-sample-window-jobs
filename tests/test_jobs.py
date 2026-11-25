from fastapi.testclient import TestClient
from sample_window_jobs import app as service
from sample_window_jobs.domain import window_result

client = TestClient(service.app)


def test_domain_full_window_and_signed_rolling_sum():
    assert window_result("single", [-2], 1) == {"reference": "single", "sums": [-2], "maximum": -2}
    assert window_result("rolling", [5, -3, -8], 2) == {"reference": "rolling", "sums": [2, -11], "maximum": 2}


def test_invalid_requests_fail_before_task_submission(monkeypatch):
    def unexpected_queue():
        raise AssertionError("invalid work should be rejected before publication")

    monkeypatch.setattr(service, "queue", unexpected_queue)
    invalid = {"reference": "width-case", "samples": [0, 1], "width": 3}
    assert client.post("/jobs", json=invalid).status_code == 400
    assert client.post("/jobs", json={**invalid, "samples": [40000]}).status_code == 422


def test_live_is_distinct_from_queue_readiness(monkeypatch):
    def unavailable_broker():
        raise KeyError("CELERY_BROKER_URL")

    monkeypatch.setattr(service, "check_connections", unavailable_broker)
    assert client.get("/health/live").status_code == 200
    assert client.get("/ready").status_code == 503
