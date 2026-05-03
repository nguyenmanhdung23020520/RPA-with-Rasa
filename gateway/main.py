from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status

from gateway.models import CallbackAck, CallbackPayload, JobAccepted, JobCreate, JobRecord
from gateway.job_store import JobStore

APP_NAME = "Automation Gateway"
APP_VERSION = "0.1.0"


def get_store() -> JobStore:
    return JobStore()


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
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Job creation will be implemented on Day 5",
    )


@app.get("/api/v1/jobs/{job_id}", response_model=JobRecord)
async def get_job(
    job_id: str,
    store: JobStore = Depends(get_store),
) -> JobRecord:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Job lookup will be implemented on Day 5",
    )


@app.post("/api/v1/callbacks/executions", response_model=CallbackAck)
async def execution_callback(
    cb: CallbackPayload,
    store: JobStore = Depends(get_store),
) -> CallbackAck:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Execution callbacks will be implemented on Day 6",
    )

