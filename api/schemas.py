from __future__ import annotations
from pydantic import BaseModel, Field


class TicketRequest(BaseModel):
    message: str = Field(..., min_length=5, max_length=2000)

    class Config:
        json_schema_extra = {
            "example": {"message": "I was charged twice for my subscription this month, can I get a refund?"}
        }


class TraceEventModel(BaseModel):
    agent: str
    action: str
    detail: str


class TicketResponse(BaseModel):
    ticket_id: str
    category: str
    response: str
    summary: str
    trace: list[TraceEventModel]


class HealthResponse(BaseModel):
    status: str
    mock_mode: bool
