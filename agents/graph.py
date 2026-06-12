"""
LangGraph assembly: builds the multi-agent support triage graph.

Flow:
    START -> router -> (billing | technical | account | general) -> summarizer -> END

Each specialist agent is a separate node; LangGraph's conditional
edges implement the routing decision based on the router's classification.
"""

from __future__ import annotations

from langgraph.graph import StateGraph, START, END

from agents.state import TicketState
from agents.nodes import (
    router_agent,
    billing_agent,
    technical_agent,
    account_agent,
    general_agent,
    summarizer_agent,
    route_decision,
)


def build_graph():
    graph = StateGraph(TicketState)

    graph.add_node("router", router_agent)
    graph.add_node("billing", billing_agent)
    graph.add_node("technical", technical_agent)
    graph.add_node("account", account_agent)
    graph.add_node("general", general_agent)
    graph.add_node("summarizer", summarizer_agent)

    graph.add_edge(START, "router")

    graph.add_conditional_edges(
        "router",
        route_decision,
        {
            "billing": "billing",
            "technical": "technical",
            "account": "account",
            "general": "general",
        },
    )

    for specialist in ["billing", "technical", "account", "general"]:
        graph.add_edge(specialist, "summarizer")

    graph.add_edge("summarizer", END)

    return graph.compile()


def run_ticket(ticket_id: str, customer_message: str) -> TicketState:
    """Run a single ticket through the multi-agent graph."""
    app = build_graph()
    initial_state: TicketState = {
        "ticket_id": ticket_id,
        "customer_message": customer_message,
        "category": None,
        "response": None,
        "summary": None,
        "trace": [],
    }
    result = app.invoke(initial_state)
    return result
