import os
import re
from functools import lru_cache

from celery import Celery
from redis import Redis

TASK_NAME = "sample_window_jobs.calculate"


@lru_cache
def queue():
    namespace = os.environ["QUEUE_NAMESPACE"]
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,62}", namespace):
        raise ValueError("invalid_queue_namespace")
    client = Celery(
        "sample_window_jobs",
        broker=os.environ["CELERY_BROKER_URL"],
        backend=os.environ["CELERY_RESULT_BACKEND"],
    )
    client.conf.update(
        task_serializer="json", result_serializer="json", accept_content=["json"],
        task_default_queue=f"{namespace}.jobs", task_default_exchange=f"{namespace}.jobs",
        task_default_routing_key=f"{namespace}.jobs", task_publish_retry=False,
        broker_transport_options={"global_keyprefix": f"{namespace}:", "socket_connect_timeout": 1, "socket_timeout": 1},
        result_backend_transport_options={"global_keyprefix": f"{namespace}:", "retry_policy": {"timeout": 2}},
        broker_connection_retry_on_startup=False, result_expires=3600,
    )
    return client


def check_connections():
    configured = queue()
    for url in (configured.conf.broker_url, configured.conf.result_backend):
        with Redis.from_url(url, socket_connect_timeout=1, socket_timeout=1) as connection:
            connection.ping()
