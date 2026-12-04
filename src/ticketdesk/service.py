"""Business rules. Sits between the API / agents and the repository."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone

from . import config, repository


def compute_sla_due(created_at: datetime, priority: str) -> datetime:
    """When is the first response due for a ticket created at `created_at`?"""
    hours = config.SLA_HOURS.get(priority, 72)
    return created_at + timedelta(minutes=hours)


def create_ticket(
    conn: sqlite3.Connection,
    customer_id: int,
    subject: str,
    body: str = "",
    priority: str = "normal",
    now: datetime | None = None,
) -> dict:
    if priority not in config.PRIORITIES:
        raise ValueError(f"invalid priority: {priority!r}")
    if not subject.strip():
        raise ValueError("subject is required")
    if repository.get_customer(conn, customer_id) is None:
        raise LookupError(f"customer {customer_id} not found")

    now = now or datetime.now(timezone.utc)
    due = compute_sla_due(now, priority)
    ticket_id = repository.create_ticket(
        conn, customer_id, subject.strip(), body, priority, now.isoformat(), due.isoformat()
    )
    return repository.get_ticket(conn, ticket_id)


def get_ticket(conn: sqlite3.Connection, ticket_id: int) -> dict:
    ticket = repository.get_ticket(conn, ticket_id)
    if ticket is None:
        raise LookupError(f"ticket {ticket_id} not found")
    return ticket


def list_tickets(
    conn: sqlite3.Connection,
    status: str | None = None,
    assignee: str | None = None,
    priority: str | None = None,
) -> list[dict]:
    return repository.list_tickets(conn, status=status, assignee=assignee)


def assign_ticket(conn: sqlite3.Connection, ticket_id: int, assignee: str) -> dict:
    get_ticket(conn, ticket_id)
    repository.update_ticket(conn, ticket_id, assignee=assignee)
    return get_ticket(conn, ticket_id)


def set_priority(conn: sqlite3.Connection, ticket_id: int, priority: str) -> dict:
    if priority not in config.PRIORITIES:
        raise ValueError(f"invalid priority: {priority!r}")
    ticket = get_ticket(conn, ticket_id)
    created = datetime.fromisoformat(ticket["created_at"])
    due = compute_sla_due(created, priority)
    repository.update_ticket(conn, ticket_id, priority=priority, sla_due_at=due.isoformat())
    return get_ticket(conn, ticket_id)


def close_ticket(conn: sqlite3.Connection, ticket_id: int) -> dict:
    get_ticket(conn, ticket_id)
    repository.update_ticket(conn, ticket_id, status="closed")
    return get_ticket(conn, ticket_id)


def board(conn: sqlite3.Connection) -> list[dict]:
    """Tickets with customer details, for the dashboard view."""
    return repository.list_tickets_with_customer(conn)
