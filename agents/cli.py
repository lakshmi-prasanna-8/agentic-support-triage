"""
CLI demo: run sample tickets through the multi-agent graph and
display a colored, real-time agent trace using `rich`.
"""

from __future__ import annotations

import time
import uuid

from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from rich import box

from agents.graph import run_ticket

console = Console()

AGENT_COLORS = {
    "Router": "cyan",
    "Billing Agent": "yellow",
    "Technical Agent": "magenta",
    "Account Agent": "green",
    "General Support Agent": "blue",
    "Summarizer": "white",
}

SAMPLE_TICKETS = [
    "I was charged twice for my subscription this month, can I get a refund?",
    "I can't log in — it keeps saying my password is incorrect even after I reset it.",
    "I need to update the email address linked to my account.",
    "The app crashes every time I try to export a report.",
    "Can you tell me more about your pricing plans?",
]


def render_trace(trace: list[dict]) -> Table:
    table = Table(box=box.SIMPLE, show_header=True, header_style="bold")
    table.add_column("Agent", width=22)
    table.add_column("Action", width=12)
    table.add_column("Detail")

    for event in trace:
        color = AGENT_COLORS.get(event["agent"], "white")
        table.add_row(
            f"[{color}]{event['agent']}[/{color}]",
            event["action"],
            event["detail"],
        )
    return table


def run_demo():
    console.print(Panel.fit(
        "[bold]Agentic Support Triage — LangGraph Multi-Agent Demo[/bold]\n"
        "Router agent classifies each ticket, hands off to a specialist agent, "
        "then a summarizer agent logs the resolution.",
        border_style="bright_blue",
    ))

    for i, message in enumerate(SAMPLE_TICKETS, 1):
        ticket_id = f"T{1000 + i}"
        console.print(f"\n[bold white on blue] TICKET {ticket_id} [/bold white on blue]")
        console.print(f"[dim]Customer:[/dim] {message}\n")

        with console.status("[bold green]Running agent graph...", spinner="dots"):
            result = run_ticket(ticket_id, message)
            time.sleep(0.3)

        console.print(render_trace(result["trace"]))

        category_color = AGENT_COLORS.get(
            {"BILLING": "Billing Agent", "TECHNICAL": "Technical Agent",
             "ACCOUNT": "Account Agent", "GENERAL": "General Support Agent"}.get(result["category"]),
            "white"
        )
        console.print(Panel(
            result["response"],
            title=f"[{category_color}]Resolution ({result['category']})[/{category_color}]",
            border_style=category_color,
        ))
        console.print(f"[dim]Summary:[/dim] {result['summary']}")
        console.print("─" * 80)


if __name__ == "__main__":
    run_demo()
