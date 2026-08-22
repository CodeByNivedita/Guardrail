import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel

from app.auth import require_api_key
from app.gateway.pipeline import run_pipeline
from app.gateway.rate_limiter import rate_limiter
from app.observability.audit import get_recent_events, log_security_event
from app.observability.metrics import metrics


router = APIRouter()


class ChatRequest(BaseModel):
    message: str


def get_client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


@router.get("/health")
def health_check():
    return {
        "status": "online",
        "service": "LLM Security Gateway"
    }


@router.post("/chat", dependencies=[Depends(require_api_key)])
def chat(request: ChatRequest, http_request: Request):
    client_key = get_client_key(http_request)
    allowed, retry_after = rate_limiter.check(client_key)

    if not allowed:
        request_id = str(uuid.uuid4())

        log_security_event(
            request_id=request_id,
            detector="rate_limit",
            action="block",
            latency_ms=0.0,
            status="rate_limited",
            stage="rate_limit",
            reason=f"client {client_key} exceeded {rate_limiter.max_requests} requests"
                   f"/{int(rate_limiter.window_seconds)}s",
        )
        metrics.record_event(
            detector="rate_limit",
            action="block",
            latency_ms=0.0,
            status="rate_limited",
        )

        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Try again in {retry_after}s.",
            headers={"Retry-After": str(retry_after)},
        )

    return run_pipeline(request.message)


@router.get("/metrics")
def get_metrics():
    return metrics.get_metrics()


@router.get("/audit/recent")
def recent_audit_events(limit: int = Query(default=20, ge=1, le=100)):
    """
    Return the most recent audit log events, newest first.
    """
    return {"events": get_recent_events(limit=limit)}