# Agentic Support Triage

A LangGraph multi-agent customer support system. A **router agent** classifies
incoming tickets, hands off to a **specialist agent** (billing, technical,
account, or general), and a **summarizer agent** produces an audit-log entry --
with the full agent trace visible in a live console UI.

Runs entirely **free in mock mode** -- no API key required to explore the graph.

[![Python](https://img.shields.io/badge/python-3.11-blue)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2-1c3d5a)](https://langchain-ai.github.io/langgraph/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.112-green)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## What this demonstrates

| Capability | Implementation |
|---|---|
| Multi-agent orchestration | LangGraph `StateGraph` with conditional routing |
| Agent specialization | Separate billing / technical / account / general agents |
| Audit trail | Accumulating trace log via LangGraph reducers |
| Two interfaces | Rich CLI demo + live web console |
| Zero-cost dev | Mock LLM mode -- full graph runs with no API key |
| Production API | FastAPI with Prometheus metrics |

---

## Quick start

```bash
git clone https://github.com/YOUR_USERNAME/agentic-support-triage.git
cd agentic-support-triage
pip install -r requirements.txt
cp env.example .env
```

### Option A -- CLI demo (rich colored trace)

```bash
python -m agents.cli
```

Runs 5 sample tickets through the graph and prints a colored agent trace
for each -- router classification, specialist handoff, and resolution.

### Option B -- Web console

```bash
uvicorn api.main:app --reload
```

Open `http://localhost:8000` -- a live "triage console" UI where you submit
a ticket and watch it move through the agent pipeline in real time.

### Tests

```bash
pytest tests/ -v
```

---

## How it works

```
START
  |
  v
Router agent --classifies--> BILLING / TECHNICAL / ACCOUNT / GENERAL
  |
  v
Specialist agent (billing | technical | account | general)
  |
  v
Summarizer agent --writes audit summary-->
  |
  v
END
```

Every node appends to a shared `trace` list (LangGraph's accumulating
reducer pattern), so the final state contains a complete record of which
agents touched the ticket and what each one did -- the basis for the
audit log shown in the UI.

See [`docs/architecture.md`](docs/architecture.md) for the full graph diagram
and design rationale.

---

## API reference

### `POST /api/v1/triage`

```json
{ "message": "I was charged twice for my subscription this month, can I get a refund?" }
```

Response:

```json
{
  "ticket_id": "TA1B2C3",
  "category": "BILLING",
  "response": "I've reviewed the charge in question. Based on our refund policy...",
  "summary": "Ticket triaged, routed to the appropriate specialist, and resolved with next steps provided to the customer.",
  "trace": [
    {"agent": "Router", "action": "classify", "detail": "Classified ticket #TA1B2C3 as BILLING"},
    {"agent": "Billing Agent", "action": "respond", "detail": "Billing Agent drafted a resolution response"},
    {"agent": "Summarizer", "action": "summarize", "detail": "Generated resolution summary for audit log"}
  ]
}
```

---

## Project structure

```
agentic-support-triage/
├── agents/
│   ├── state.py        # TypedDict shared state with accumulating trace
│   ├── nodes.py         # Router + specialist + summarizer agent functions
│   ├── graph.py          # LangGraph StateGraph assembly
│   ├── llm.py             # OpenAI wrapper + free MockChatModel
│   └── cli.py              # Rich-based CLI demo
├── api/
│   ├── main.py           # FastAPI app, serves web UI at /
│   ├── routes.py          # /triage, /health, /metrics
│   └── schemas.py
├── web/
│   └── index.html        # Live triage console UI
├── monitoring/
│   └── prometheus_metrics.py
├── tests/
└── docs/
    └── architecture.md
```

---

## Using real GPT-4

Set in `.env`:

```
MOCK_LLM=false
OPENAI_API_KEY=sk-...
```

The router and specialist agents will use GPT-4 for classification and
response drafting instead of the keyword-based mock.

---

## Tech stack

| Layer | Technology |
|---|---|
| Agent orchestration | LangGraph |
| LLM | OpenAI GPT-4o (or free mock mode) |
| API | FastAPI + Pydantic |
| CLI | Rich |
| Web UI | Vanilla HTML/CSS/JS -- live agent trace console |
| Monitoring | Prometheus |

---

## License

MIT
