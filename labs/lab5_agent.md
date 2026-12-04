# Lab 5: Make an agent safe to run unattended (30 min)

**Skills:** AI/agent workflows, guardrails at the tool boundary, designing contracts · **Check:** `make lab5`

## Scenario

`src/ticketdesk/agents/` holds a small triage agent: a loop that asks a model what to do, runs
the tool it picks, and feeds the result back. The "model" is a script (`ScriptedLLM`), so
everything is deterministic and offline. Before this agent can run overnight it needs
guardrails. You are using an agent to build an agent.

## The contract (also in the test file's docstring)

1. **Step budget.** A runaway loop stops at `max_steps` (default `config.DEFAULT_MAX_STEPS`) with `status == "max_steps_exceeded"`.
2. **Errors are observations.** If a tool fails (missing ticket, unknown tool, bad arguments), the model gets a tool message containing `error`; the run continues. The agent never crashes.
3. **Roster.** Assigning to someone not in `config.AGENT_ROSTER` fails and leaves the ticket unchanged.
4. **Human approval.** Closing an **urgent** ticket does not happen. The ticket stays open, the tool message contains `approval_required`, and `result.pending_approvals == [{"ticket_id": id, "action": "close_ticket"}]`.
5. **New tool.** `get_customer_history(customer_id)` returns that customer's tickets (id, subject, status, priority).

## Method

1. Read the tests, then ask the agent to explain the loop and *where each guardrail should live* (tool layer vs. loop). Argue with it; there are trade-offs.
2. Implement in this order: step budget, error handling, roster, approvals, new tool.
3. After each, `make lab5`.

## Starter prompt (improve it)

> Make `agents/triage.py` and `agents/tools.py` satisfy the contract in
> `tests/test_lab5_agent.py`. Put validation and approval checks in the tool layer so every
> caller benefits; keep the loop simple. Reuse `service.py`; don't duplicate business rules.
> Explain the design in 5 lines before editing.

## What good looks like

- The loop is still short and readable. Safety logic is in one obvious place.
- `ToolRegistry.call` never raises; failures become structured results.
- A teammate could add a new risky tool and know how to mark it as needing approval.

## Watch for

- Catching `Exception` broadly and hiding real bugs.
- Business rules (roster, approval) duplicated in several tools.
- Approval implemented by prompt text instead of code. A model can ignore a prompt; it cannot ignore a code path.

## Discussion

- Which guardrails would you want if the model were a real LLM that can be wrong or manipulated by ticket text?
- How would you test the agent against a *real* model without making the suite flaky?

## Stretch

Add an `audit_log` list to `TriageResult` recording every tool call, its arguments and its outcome, so a human can review what the agent did overnight.

## Codex in this lab

- Require a 5-line design note before any code. Argue about where each guardrail belongs.
- Run `/status` before and after: confirm you are not in a more permissive mode than you intended.
- Stretch (`audit_log`): see how it extends the contract without breaking tests.
