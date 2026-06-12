"""
LLM wrapper supporting OpenAI and a free mock mode.
Mock mode uses simple keyword-based logic so the whole graph
runs and demos correctly without any API key.
"""

from __future__ import annotations

import os
import re
from dotenv import load_dotenv

load_dotenv()


class MockChatModel:
    """
    Deterministic mock LLM. Each agent passes a `role` hint via the
    system message so the mock can return role-appropriate responses
    based on keyword matching against the ticket text.
    """

    def invoke(self, messages: list) -> "MockMessage":
        system = ""
        human = ""
        for m in messages:
            role = getattr(m, "type", "")
            if role == "system":
                system = m.content
            elif role == "human":
                human = m.content

        text = human.lower()

        if "classify" in system.lower():
            content = self._classify(text)
        elif "billing" in system.lower():
            content = self._billing_response(text)
        elif "technical" in system.lower():
            content = self._technical_response(text)
        elif "account" in system.lower():
            content = self._account_response(text)
        elif "summar" in system.lower():
            content = self._summary(text)
        else:
            content = "Acknowledged. A specialist will review this shortly."

        return MockMessage(content)

    def _classify(self, text: str) -> str:
        if any(w in text for w in ["charge", "invoice", "bill", "refund", "payment", "subscription", "price"]):
            return "BILLING"
        if any(w in text for w in ["error", "bug", "crash", "not working", "login", "password", "broken", "issue", "fails"]):
            return "TECHNICAL"
        if any(w in text for w in ["account", "email", "username", "delete", "profile", "settings", "access"]):
            return "ACCOUNT"
        return "GENERAL"

    def _billing_response(self, text: str) -> str:
        if "refund" in text:
            return ("I've reviewed the charge in question. Based on our refund policy, "
                    "I'm initiating a refund request — you should see this reflected "
                    "within 5-7 business days. A confirmation email will follow.")
        if "subscription" in text or "cancel" in text:
            return ("I can help with your subscription. I've flagged this account for "
                    "subscription review — our billing team will confirm any changes "
                    "and there will be no further charges pending resolution.")
        return ("I've reviewed your billing inquiry. The charge appears consistent with "
                "your current plan, but I've escalated this to our billing specialists "
                "for a detailed statement breakdown within 24 hours.")

    def _technical_response(self, text: str) -> str:
        if "login" in text or "password" in text:
            return ("This looks like an authentication issue. I've triggered a password "
                    "reset link to your registered email and cleared any account lockouts. "
                    "Please try logging in again in a few minutes.")
        if "crash" in text or "error" in text:
            return ("Thanks for the details — this matches a known issue our engineering "
                    "team is tracking. I've logged this occurrence and attached it to the "
                    "existing bug ticket. A fix is expected in the next release cycle.")
        return ("I've logged this technical issue with full details from your message. "
                "Our engineering team will investigate and follow up within 1 business day.")

    def _account_response(self, text: str) -> str:
        if "delete" in text:
            return ("I understand you'd like to delete your account. I've started the "
                    "account deletion process — per policy, this completes in 30 days "
                    "and can be cancelled by logging back in during that period.")
        if "email" in text or "username" in text:
            return ("I've updated the account details as requested. Please verify the "
                    "change via the confirmation email sent to your new address.")
        return ("I've reviewed your account settings request and applied the requested "
                "changes. Let us know if anything looks incorrect.")

    def _summary(self, text: str) -> str:
        return "Ticket triaged, routed to the appropriate specialist, and resolved with next steps provided to the customer."


class MockMessage:
    def __init__(self, content: str):
        self.content = content


def get_llm():
    """Return a chat model — mock or real OpenAI based on MOCK_LLM env var."""
    if os.getenv("MOCK_LLM", "true").lower() == "true":
        return MockChatModel()

    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o"),
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=float(os.getenv("TEMPERATURE", 0.1)),
    )
