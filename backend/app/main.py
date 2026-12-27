from fastapi import FastAPI

from app.events import router as events_router

app = FastAPI(
    title="NorthGuard AI",
    description="Rust server moderation and monitoring service",
    version="0.2.0",
)

app.include_router(events_router)


@app.get("/health/live", tags=["health"])
async def liveness() -> dict[str, str]:
    """Process liveness. This endpoint must not depend on external services."""
    return {"status": "ok"}


@app.get("/health/ready", tags=["health"])
async def readiness() -> dict[str, str]:
    """MVP readiness; external dependency checks will be added with PostgreSQL/Redis."""
    return {"status": "ready", "mode": "observe_only"}
