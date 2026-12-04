"""Stage 3: write cleaned rows to the database (idempotent upsert)."""
from __future__ import annotations

import sqlite3

from .. import repository


def load_tickets(conn: sqlite3.Connection, rows: list[dict]) -> int:
    for row in rows:
        customer_id = repository.upsert_customer(conn, row["customer_email"], row["customer_name"])
        repository.upsert_ticket_by_ref(
            conn,
            external_ref=row["ref"],
            customer_id=customer_id,
            subject=row["subject"],
            body=row["body"],
            priority=row["priority"],
            status=row["status"],
            updated_at=row["updated_at"],
        )
    conn.commit()
    return len(rows)
