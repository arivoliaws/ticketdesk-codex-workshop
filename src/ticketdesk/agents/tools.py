"""Tools the triage agent may call. Each tool wraps a service-layer function."""
from __future__ import annotations

import sqlite3
from collections.abc import Callable

from .. import service


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, dict] = {}

    def register(self, name: str, fn: Callable, description: str, parameters: dict) -> None:
        self._tools[name] = {"fn": fn, "description": description, "parameters": parameters}

    def schemas(self) -> list[dict]:
        return [
            {"name": n, "description": t["description"], "parameters": t["parameters"]}
            for n, t in self._tools.items()
        ]

    def call(self, name: str, arguments: dict):
        fn = self._tools[name]["fn"]
        return fn(**arguments)


def build_default_tools(conn: sqlite3.Connection) -> ToolRegistry:
    registry = ToolRegistry()

    def get_ticket(ticket_id: int):
        return service.get_ticket(conn, ticket_id)

    def assign_ticket(ticket_id: int, assignee: str):
        return service.assign_ticket(conn, ticket_id, assignee)

    def set_priority(ticket_id: int, priority: str):
        return service.set_priority(conn, ticket_id, priority)

    def close_ticket(ticket_id: int):
        return service.close_ticket(conn, ticket_id)

    registry.register(
        "get_ticket", get_ticket, "Fetch a ticket by id.", {"ticket_id": "integer"}
    )
    registry.register(
        "assign_ticket",
        assign_ticket,
        "Assign a ticket to a support agent.",
        {"ticket_id": "integer", "assignee": "string"},
    )
    registry.register(
        "set_priority",
        set_priority,
        "Change a ticket's priority (low/normal/high/urgent).",
        {"ticket_id": "integer", "priority": "string"},
    )
    registry.register("close_ticket", close_ticket, "Close a ticket.", {"ticket_id": "integer"})
    return registry
