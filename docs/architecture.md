# Architecture

## Graph structure

```
START
  |
  v
+---------+
| Router  |  Classifies ticket: BILLING / TECHNICAL / ACCOUNT / GENERAL
+----+----+
     | conditional edge (route_decision)
     +--------------+--------------+--------------+
     v              v              v              v
+---------+   +-----------+  +----------+   +---------+
| Billing |   | Technical |  | Account  |   | General |
+----+----+   +-----+-----+  +----+-----+   +----+----+
     +--------------+--------------+--------------+
                     |
                     v
              +-------------+
              | Summarizer  |  Produces audit-log summary
              +------+------+
                     |
                     v
                    END
```

## State

The shared `TicketState` is a `TypedDict` passed between all nodes:

- `ticket_id`, `customer_message` -- input
- `category` -- set by the router
- `response` -- set by the specialist agent
- `summary` -- set by the summarizer
- `trace` -- accumulated via LangGraph's `Annotated[list, operator.add]` reducer,
  so every node appends to the trace without overwriting previous entries

## Why LangGraph over a plain chain

A linear LangChain chain can't express conditional branching cleanly -- you'd
need nested if/else around chain calls. LangGraph's `add_conditional_edges`
makes the routing decision a first-class part of the graph definition, and
the accumulating `trace` field gives a built-in audit log of every agent's
contribution, which is exactly the kind of artifact compliance teams want
in regulated environments.

## Mock mode

`agents/llm.py` provides a `MockChatModel` that uses keyword matching to
produce role-appropriate responses. This lets the entire graph -- routing,
specialist handoff, summarization -- run end-to-end with zero API cost.
Set `MOCK_LLM=false` and provide `OPENAI_API_KEY` to use real GPT-4 reasoning
for classification and response drafting.
