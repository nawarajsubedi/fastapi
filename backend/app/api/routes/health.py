from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel

router = APIRouter(prefix="/health", tags=["health"])

class HealthResponse(BaseModel):
    status: str
    
    
class ModelCheck(BaseModel):
    name: str
    ok: bool
    latency_ms: float | None = None
    error: str | None = None
    
class ReadinessResponse(BaseModel):
    status: str  # "ok" or "unavailable"
    models: list[ModelCheck]   
def _check(name: str, probe: Callable[[], object]) -> ModelCheck:
    start = time.perf_counter()
    try:
        probe()
    except Exception as exc:  # missing from app.state, or inference failed
        return ModelCheck(name=name, ok=False, error=f"{type(exc).__name__}: {exc}")
    return ModelCheck(name=name, ok=True, latency_ms=round((time.perf_counter() - start) * 1000, 1))

@router.get("", response_model=HealthResponse)
def liveness():
    """Is the process up? Cheap, no dependencies."""
    return HealthResponse(status="ok")


@router.get("/ready", response_model=ReadinessResponse)
def readiness(request: Request, response: Response):
    pass