from typing import Annotated
from uuid import UUID

from fastapi import FastAPI, HTTPException
from kombu.exceptions import KombuError
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from redis.exceptions import RedisError

from .queue_config import TASK_NAME, check_connections, queue

Sample = Annotated[StrictInt, Field(ge=-10_000, le=10_000)]


class WindowRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9-]{0,47}$")
    samples: list[Sample] = Field(min_length=1, max_length=128)
    width: StrictInt = Field(ge=1, le=128)


app = FastAPI(title="Sample Window Jobs")


@app.get("/health/live")
def live():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        check_connections()
    except (KeyError, ValueError, RedisError):
        raise HTTPException(503, "queue_unavailable") from None
    return {"status": "ready"}


@app.post("/jobs", status_code=202)
def submit(work: WindowRequest):
    if work.width > len(work.samples):
        raise HTTPException(400, "invalid_window_width")
    try:
        job = queue().send_task(TASK_NAME, args=[work.reference, work.samples, work.width], retry=False)
    except (KeyError, ValueError, RedisError, KombuError):
        raise HTTPException(503, "queue_unavailable") from None
    return {"job_id": job.id}


@app.get("/jobs/{job_id}")
def status(job_id: UUID):
    try:
        job = queue().AsyncResult(str(job_id))
        state = job.state
        result = job.result if state == "SUCCESS" else None
    except (KeyError, ValueError, RedisError, KombuError):
        raise HTTPException(503, "queue_unavailable") from None
    return {"job_id": str(job_id), "state": state, "result": result}
