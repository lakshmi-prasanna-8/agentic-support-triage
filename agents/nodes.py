"""
Agent node implementations for the support triage graph.

Agents:
  - router_agent: classifies the ticket into BILLING / TECHNICAL / ACCOUNT / GENERAL
  - billing_agent, technical_agent, account_agent, general_agent: specialist responders
  - summarizer_agent: produces a final resolution summary for the trace log
"""

from __future__ import annotations

from langchain_core.messages import SystemMessage, HumanMessage

from agents.llm import get_llm
from agents.state import TicketState

llm = get_llm()


def router_agent(state: TicketState) -> dict:
    """Classify the incoming ticket into a category."""
    messages = [
        SystemMessage(content=(
            "You are a triage router. Classify the support ticket into exactly one "
            "of: BILLING, TECHNICAL, ACCOUNT, GENERAL. Respond with only the category word. "
            "This is a CLASSIFY task."
        )),
        HumanMessage(content=state["customer_message"]),
    ]
    result = llm.invoke(messages)
    category = result.content.strip().upper()
    if category not in {"BILLING", "TECHNICAL", "ACCOUNT", "GENERAL"}:
        category = "GENERAL"

    return {
        "category": category,
        "trace": [{
            "agent": "Router",
            "action": "classify",
            "detail": f"Classified ticket #{state['ticket_id']} as {category}",
        }],
    }


def _specialist_agent(state: TicketState, role: str, label: str) -> dict:
    messages = [
        SystemMessage(content=(
            f"You are the {role} support specialist. Resolve the customer's issue "
            f"with a clear, empathetic, actionable response. This is a {role.upper()} task."
        )),
        HumanMessage(content=state["customer_message"]),
    ]
    result = llm.invoke(messages)
    return {
        "response": result.content,
        "trace": [{
            "agent": label,
            "action": "respond",
            "detail": f"{label} drafted a resolution response",
        }],
    }


def billing_agent(state: TicketState) -> dict:
    return _specialist_agent(state, "billing", "Billing Agent")


def technical_agent(state: TicketState) -> dict:
    return _specialist_agent(state, "technical", "Technical Agent")


def account_agent(state: TicketState) -> dict:
    return _specialist_agent(state, "account", "Account Agent")


def general_agent(state: TicketState) -> dict:
    return _specialist_agent(state, "general", "General Support Agent")


def summarizer_agent(state: TicketState) -> dict:
    """Produce a short resolution summary for logging/audit."""
    messages = [
        SystemMessage(content=(
            "You are a QA summarizer. Summarize how this ticket was triaged and "
            "resolved in one sentence. This is a SUMMARIZE task."
        )),
        HumanMessage(content=(
            f"Category: {state['category']}\n"
            f"Customer message: {state['customer_message']}\n"
            f"Agent response: {state['response']}"
        )),
    ]
    result = llm.invoke(messages)
    return {
        "summary": result.content,
        "trace": [{
            "agent": "Summarizer",
            "action": "summarize",
            "detail": "Generated resolution summary for audit log",
        }],
    }


def route_decision(state: TicketState) -> str:
    """Conditional edge: route to the correct specialist based on category."""
    return {
        "BILLING": "billing",
        "TECHNICAL": "technical",
        "ACCOUNT": "account",
        "GENERAL": "general",
    }.get(state["category"], "general")
