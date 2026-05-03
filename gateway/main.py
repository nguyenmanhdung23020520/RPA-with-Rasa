from fastapi import FastAPI

app = FastAPI(
    title="Automation Gateway",
    description="FastAPI gateway for AI Agent and RPA workflow automation",
    version="0.1.0",
)


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}
