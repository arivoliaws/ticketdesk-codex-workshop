"""Model interface plus a deterministic scripted model for tests and workshops.

Swap `ScriptedLLM` for a real client that implements `LLMClient` to run against a live model.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class ToolCall:
    name: str
    arguments: dict = field(default_factory=dict)


@dataclass
class LLMResponse:
    content: str | None = None
    tool_call: ToolCall | None = None


class LLMClient(Protocol):
    def complete(self, messages: list[dict], tools: list[dict]) -> LLMResponse: ...


def tool(name: str, **arguments) -> LLMResponse:
    return LLMResponse(tool_call=ToolCall(name, arguments))


def say(text: str) -> LLMResponse:
    return LLMResponse(content=text)


class ScriptedLLM:
    """Returns pre-written responses in order. Fails fast on runaway loops."""

    def __init__(self, script: list[LLMResponse], repeat_last: bool = False, hard_limit: int = 100):
        self.script = script
        self.repeat_last = repeat_last
        self.hard_limit = hard_limit
        self.calls = 0

    def complete(self, messages: list[dict], tools: list[dict]) -> LLMResponse:
        self.calls += 1
        if self.calls > self.hard_limit:
            raise RuntimeError("runaway agent loop: model called too many times")
        index = self.calls - 1
        if index < len(self.script):
            return self.script[index]
        if self.repeat_last:
            return self.script[-1]
        raise RuntimeError("script exhausted")
