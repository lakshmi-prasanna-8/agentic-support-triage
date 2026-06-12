"""Shared state object passed between agents in the graph."""

from __future__ import annotations

from typing import TypedDict, Annotated
import operator


class TraceEvent(TypedDict):
    agent: str
    action: str
    detail: str


class TicketState(TypedDict):
    ticket_id: str
    customer_message: str
    category: str | None
    response: str | None
    summary: str | None
    trace: Annotated[list[TraceEvent], operator.add]
