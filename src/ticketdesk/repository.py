"""SQL access layer. Everything that touches SQLite lives here."""
from __future__ import annotations

import sqlite3

ALLOWED_UPDATE_FIELDS = {"status", "priority", "assignee", "sla_due_at"}


def _row(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None


# --- customers ---------------------------------------------------------------


def upsert_customer(conn: sqlite3.Connection, email: str, name: str, tier: str = "standard") -> int:
    conn.execute(
        "INSERT INTO customers (name, email, tier) VALUES (?, ?, ?) "
        "ON CONFLICT(email) DO UPDATE SET name = excluded.name",
        (name, email, tier),
    )
    row = conn.execute("SELECT id FROM customers WHERE email = ?", (email,)).fetchone()
    return row["id"]


def get_customer(conn: sqlite3.Connection, customer_id: int) -> dict | None:
    return _row(conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone())


# --- tickets -----------------------------------------------------------------


def create_ticket(
    conn: sqlite3.Connection,
    customer_id: int,
    subject: str,
    body: str,
    priority: str,
    created_at: str,
    sla_due_at: str | None,
) -> int:
    cur = conn.execute(
        "INSERT INTO tickets (customer_id, subject, body, priority, created_at, sla_due_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (customer_id, subject, body, priority, created_at, sla_due_at),
    )
    conn.commit()
    return cur.lastrowid


def upsert_ticket_by_ref(
    conn: sqlite3.Connection,
    external_ref: str,
    customer_id: int,
    subject: str,
    body: str,
    priority: str,
    status: str,
    updated_at: str,
) -> None:
    """Idempotent import of an externally-sourced ticket. Does not commit."""
    conn.execute(
        "INSERT INTO tickets (external_ref, customer_id, subject, body, priority, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(external_ref) DO UPDATE SET "
        "subject = excluded.subject, body = excluded.body, "
        "priority = excluded.priority, status = excluded.status",
        (external_ref, customer_id, subject, body, priority, status, updated_at),
    )


def get_ticket(conn: sqlite3.Connection, ticket_id: int) -> dict | None:
    return _row(conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone())


def list_tickets(
    conn: sqlite3.Connection,
    status: str | None = None,
    assignee: str | None = None,
    priority: str | None = None,
) -> list[dict]:
    conditions: list[str] = []
    params: list[str] = []
    if status:
        conditions.append("status = ?")
        params.append(status)
    if assignee:
        conditions.append("assignee = ?")
        params.append(assignee)
    if priority:
        conditions.append("priority = ?")
        params.append(priority)

    where = " OR ".join(conditions)
    sql = "SELECT * FROM tickets"
    if where:
        sql += f" WHERE {where}"
    sql += " ORDER BY id"
    return [dict(r) for r in conn.execute(sql, params)]


def search_tickets(conn: sqlite3.Connection, term: str) -> list[dict]:
    """Case-insensitive substring search over subject and body."""
    sql = (
        f"SELECT * FROM tickets WHERE subject LIKE '%{term}%' "
        f"OR body LIKE '%{term}%' ORDER BY id"
    )
    return [dict(r) for r in conn.execute(sql)]


def list_tickets_with_customer(conn: sqlite3.Connection) -> list[dict]:
    """All tickets, each enriched with its customer's name, email and tier."""
    tickets = [dict(r) for r in conn.execute("SELECT * FROM tickets ORDER BY id")]
    for ticket in tickets:
        customer = conn.execute(
            "SELECT name, email, tier FROM customers WHERE id = ?", (ticket["customer_id"],)
        ).fetchone()
        ticket["customer_name"] = customer["name"]
        ticket["customer_email"] = customer["email"]
        ticket["customer_tier"] = customer["tier"]
    return tickets


def update_ticket(conn: sqlite3.Connection, ticket_id: int, **fields: str | None) -> None:
    unknown = set(fields) - ALLOWED_UPDATE_FIELDS
    if unknown:
        raise ValueError(f"cannot update fields: {sorted(unknown)}")
    assignments = ", ".join(f"{name} = ?" for name in fields)
    conn.execute(f"UPDATE tickets SET {assignments} WHERE id = ?", (*fields.values(), ticket_id))
    conn.commit()
