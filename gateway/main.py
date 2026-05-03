from fastapi import Depends, FastAPI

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
