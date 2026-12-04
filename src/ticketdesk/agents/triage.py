"""The triage agent loop: ask the model, run the tool it picks, feed the result back."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .llm import LLMClient
from .tools import ToolRegistry

SYSTEM_PROMPT = (
    "You are a support triage agent. Inspect the ticket, set a sensible priority, "
    "assign it to an available agent, and summarise what you did."
)


@dataclass
class TriageResult:
    status: str
    summary: str | None
    steps: int
    messages: list[dict] = field(default_factory=list)
    pending_approvals: list[dict] = field(default_factory=list)


def run_triage(
    llm: LLMClient, tools: ToolRegistry, ticket_id: int, max_steps: int | None = None
) -> TriageResult:
    messages: list[dict] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Triage ticket {ticket_id}."},
    ]
    steps = 0

    while True:
        response = llm.complete(messages, tools.schemas())
        steps += 1

        if response.tool_call is None:
            return TriageResult(
                status="completed", summary=response.content, steps=steps, messages=messages
            )

        call = response.tool_call
        result = tools.call(call.name, call.arguments)
        messages.append(
            {"role": "assistant", "tool_call": {"name": call.name, "arguments": call.arguments}}
        )
        messages.append({"role": "tool", "name": call.name, "content": json.dumps(result)})
