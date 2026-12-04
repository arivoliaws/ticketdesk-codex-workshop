"""Lab 4: SQL safety and performance."""
import pytest

from ticketdesk import repository

pytestmark = pytest.mark.lab4


def _ids(rows):
    return [r["id"] for r in rows]


def test_search_finds_matches_case_insensitively(conn):
    assert _ids(repository.search_tickets(conn, "LOGIN")) == [1]


def test_search_is_not_injectable(conn):
    assert repository.search_tickets(conn, "' OR '1'='1") == []


def test_search_handles_apostrophes(conn):
    assert _ids(repository.search_tickets(conn, "can't")) == [4]


def test_search_treats_percent_literally(conn):
    assert repository.search_tickets(conn, "%") == []


def test_search_endpoint_is_safe(client):
    resp = client.get("/tickets/search", params={"q": "x' OR 1=1 --"})
    assert resp.status_code == 200
    assert resp.json() == []


def test_board_uses_constant_number_of_queries(conn):
    statements: list[str] = []
    conn.set_trace_callback(statements.append)
    rows = repository.list_tickets_with_customer(conn)
    conn.set_trace_callback(None)

    selects = [s for s in statements if s.lstrip().upper().startswith("SELECT")]
    assert len(rows) == 8
    assert rows[0]["customer_name"] == "Ana Silva"
    assert len(selects) <= 2, f"expected a JOIN, saw {len(selects)} SELECTs"


def test_status_assignee_lookup_uses_an_index(conn):
    plan = conn.execute(
        "EXPLAIN QUERY PLAN SELECT * FROM tickets WHERE status = 'open' AND assignee = 'ana'"
    ).fetchall()
    details = " ".join(row["detail"] for row in plan).upper()
    assert "USING INDEX" in details or "USING COVERING INDEX" in details
