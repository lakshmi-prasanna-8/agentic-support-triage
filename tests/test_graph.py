"""Tests for the multi-agent triage graph (runs in mock mode)."""

import os
os.environ["MOCK_LLM"] = "true"

import pytest
from agents.graph import run_ticket


class TestTriageGraph:
    def test_billing_routing(self):
        result = run_ticket("T1", "I was charged twice for my subscription, can I get a refund?")
        assert result["category"] == "BILLING"
        assert "refund" in result["response"].lower()
        assert len(result["trace"]) >= 2

    def test_technical_routing(self):
        result = run_ticket("T2", "I can't log in, my password reset isn't working.")
        assert result["category"] == "TECHNICAL"

    def test_account_routing(self):
        result = run_ticket("T3", "I need to update the email address on my account.")
        assert result["category"] == "ACCOUNT"

    def test_general_routing(self):
        result = run_ticket("T4", "Can you tell me more about your pricing plans?")
        assert result["category"] == "GENERAL"

    def test_trace_contains_router_and_summarizer(self):
        result = run_ticket("T5", "My app keeps crashing on export.")
        agents = [e["agent"] for e in result["trace"]]
        assert "Router" in agents
        assert "Summarizer" in agents

    def test_summary_present(self):
        result = run_ticket("T6", "I was double charged this month.")
        assert result["summary"]
        assert isinstance(result["summary"], str)

    def test_response_present(self):
        result = run_ticket("T7", "The export button does nothing when clicked.")
        assert result["response"]
        assert len(result["response"]) > 0
