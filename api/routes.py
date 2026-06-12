from __future__ import annotations

import logging
import os
import uuid

from fastapi import APIRouter, HTTPException
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

from api.schemas import TicketRequest, TicketResponse, HealthResponse
from agents.graph import run_ticket
from monitoring.prometheus_metrics import TICKETS_PROCESSED, CATEGORY_COUNTER

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        mock_mode=os.getenv("MOCK_LLM", "true").lower() == "true",
    )


@router.post("/triage", response_model=TicketResponse)
async def triage(request: TicketRequest):
    """
    Run a customer support ticket through the multi-agent triage graph.
    Returns the routing decision, specialist response, and full agent trace.
    """
    ticket_id = f"T{uuid.uuid4().hex[:6].upper()}"
    try:
        result = run_ticket(ticket_id, request.message)
    except Exception as e:
        logger.exception("Triage failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))

    TICKETS_PROCESSED.inc()
    CATEGORY_COUNTER.labels(category=result["category"]).inc()

    return TicketResponse(
        ticket_id=ticket_id,
        category=result["category"],
        response=result["response"],
        summary=result["summary"],
        trace=result["trace"],
    )


@router.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
