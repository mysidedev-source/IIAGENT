from fastapi import FastAPI

app = FastAPI(
    title="NorthGuard AI",
    description="Rust server moderation and monitoring service",
    version="0.1.0",
)


@app.get("/health/live", tags=["health"])
async def liveness() -> dict[str, str]:
    """Process liveness. This endpoint must not depend on external services."""
    return {"status": "ok"}


@app.get("/health/ready", tags=["health"])
async def readiness() -> dict[str, str]:
    """Readiness placeholder; dependency checks will be added with the database."""
    return {"status": "ready", "mode": "observe_only"}
