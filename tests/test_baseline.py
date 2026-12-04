"""Healthy behaviour. These pass at the start and must still pass after every lab."""
from pathlib import Path

import pytest

from ticketdesk.agents.llm import ScriptedLLM, say, tool
from ticketdesk.agents.tools import build_default_tools
from ticketdesk.agents.triage import run_triage
from ticketdesk.pipeline.ingest import read_csv
from ticketdesk.pipeline.transform import clean_records

pytestmark = pytest.mark.baseline

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_tickets.csv"


def test_create_and_get_ticket(client):
    created = client.post("/tickets", json={"customer_id": 1, "subject": "Hello"})
    assert created.status_code == 201
    fetched = client.get(f"/tickets/{created.json()['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["subject"] == "Hello"


def test_unknown_ticket_is_404(client):
    assert client.get("/tickets/9999").status_code == 404


def test_invalid_priority_is_422(client):
    resp = client.post("/tickets", json={"customer_id": 1, "subject": "x", "priority": "meh"})
    assert resp.status_code == 422


def test_assign_and_close(client):
    assigned = client.patch("/tickets/5/assign", json={"assignee": "cy"})
    assert assigned.json()["assignee"] == "cy"
    closed = client.post("/tickets/5/close")
    assert closed.json()["status"] == "closed"


def test_list_all_tickets(client):
    assert len(client.get("/tickets").json()) == 8


def test_clean_records_normalises_simple_row():
    rows = [
        {
            "ref": " T-1 ",
            "customer_email": " ANA@Acme.io ",
            "customer_name": "Ana",
            "subject": "  Hi ",
            "body": "b",
            "priority": "critical",
            "status": "OPEN",
            "updated_at": "2025-01-01T00:00:00Z",
        }
    ]
    good = clean_records(rows).good
    assert len(good) == 1
    assert good[0]["ref"] == "T-1"
    assert good[0]["customer_email"] == "ana@acme.io"
    assert good[0]["subject"] == "Hi"
    assert good[0]["priority"] == "urgent"
    assert good[0]["status"] == "open"


def test_read_csv_returns_all_rows():
    assert len(read_csv(SAMPLE)) == 8


def test_triage_happy_path(conn):
    llm = ScriptedLLM([tool("get_ticket", ticket_id=1), say("All done.")])
    result = run_triage(llm, build_default_tools(conn), ticket_id=1)
    assert result.status == "completed"
    assert result.steps == 2
    assert result.summary == "All done."
