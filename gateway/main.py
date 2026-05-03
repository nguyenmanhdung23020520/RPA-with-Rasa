from datetime import datetime, timezone
from uuid import uuid4

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status

from gateway.job_store import JobStore
from gateway.models import CallbackAck, CallbackPayload, JobAccepted, JobCreate, JobRecord, JobStatus

APP_NAME = "Automation Gateway"
APP_VERSION = "0.1.0"


def get_store() -> JobStore:
    return JobStore()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_job_id() -> str:
    return f"JOB-{uuid4().hex[:12].upper()}"


def new_event_id() -> str:
    return f"EVT-{uuid4().hex[:12].upper()}"


app = FastAPI(
    title=APP_NAME,
    description="FastAPI gateway for AI Agent and RPA workflow automation",
    version=APP_VERSION,
)


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "service": APP_NAME,
        "version": APP_VERSION,
        "status": "running",
    }


@app.get("/healthz")
async def healthz(store: JobStore = Depends(get_store)) -> dict[str, str]:
    return {
        "status": "ok",
        "database": str(store.db_path),
    }


@app.post(
    "/api/v1/jobs",
    response_model=JobAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_job(
    job: JobCreate,
    background_tasks: BackgroundTasks,
    store: JobStore = Depends(get_store),
) -> JobAccepted:
    now = utc_now()
    job_id = new_job_id()

    store.create_job(
        {
            "job_id": job_id,
            "job_type": job.job_type.value,
            "sender_id": job.sender_id,
            "payload": job.payload,
            "status": JobStatus.QUEUED.value,
            "idempotency_key": job.idempotency_key,
            "correlation_id": job.correlation_id,
            "created_at": now,
            "updated_at": now,
        }
    )

    store.append_event(
        {
            "event_id": new_event_id(),
            "job_id": job_id,
            "step_name": "job_created",
            "actor": "gateway",
            "status": JobStatus.QUEUED.value,
            "started_at": now,
            "ended_at": now,
            "message": "Job accepted by gateway",
        }
    )

    return JobAccepted(
        job_id=job_id,
        status=JobStatus.QUEUED,
        message="Job accepted",
    )


@app.get("/api/v1/jobs/{job_id}", response_model=JobRecord)
async def get_job(
    job_id: str,
    store: JobStore = Depends(get_store),
) -> JobRecord:
    job = store.get_job(job_id)

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )

    return JobRecord(**job)


@app.post("/api/v1/callbacks/executions", response_model=CallbackAck)
async def execution_callback(
    cb: CallbackPayload,
    store: JobStore = Depends(get_store),
) -> CallbackAck:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Execution callbacks will be implemented on Day 6",
    )
