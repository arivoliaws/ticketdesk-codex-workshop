"""Deterministic demo data used by the tests and for local exploration."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from . import repository, service

BASE_TIME = datetime(2025, 3, 1, 9, 0, tzinfo=timezone.utc)

CUSTOMERS = [
    ("Ana Silva", "ana@acme.io", "premium"),
    ("Bo Chen", "bo@globex.com", "standard"),
    ("Cy Park", "cy@initech.com", "standard"),
]

# (customer_id, subject, body, priority, status, assignee)
TICKETS = [
    (1, "Login loop on SSO", "Users bounce back to the login page", "urgent", "open", "ana"),
    (1, "Export CSV is slow", "Export takes minutes for large accounts", "normal", "open", "bo"),
    (2, "Invoice PDF blank", "The invoice PDF export is empty", "high", "open", "ana"),
    (2, "Can't reset password", "Reset email never arrives", "high", "closed", "ana"),
    (3, "Dark mode request", "Please add a dark theme", "low", "open", None),
    (3, "Webhook retries failing", "Retries return HTTP 500", "urgent", "open", "bo"),
    (1, "Billing address typo", "Street name is misspelled", "low", "closed", "bo"),
    (2, "API rate limit question", "What is the limit per minute?", "normal", "open", "ana"),
]


def seed_demo(conn: sqlite3.Connection) -> None:
    for name, email, tier in CUSTOMERS:
        repository.upsert_customer(conn, email, name, tier)
    conn.commit()
    for customer_id, subject, body, priority, status, assignee in TICKETS:
        ticket = service.create_ticket(conn, customer_id, subject, body, priority, now=BASE_TIME)
        repository.update_ticket(conn, ticket["id"], status=status, assignee=assignee)
