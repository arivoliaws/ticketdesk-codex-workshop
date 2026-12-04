"""Lab 1: bugs reported by support. The root causes are spread across several files."""
from datetime import datetime, timedelta, timezone

import pytest

from ticketdesk.service import compute_sla_due

pytestmark = pytest.mark.lab1

T0 = datetime(2025, 3, 1, 9, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    "priority,hours", [("urgent", 4), ("high", 24), ("normal", 72), ("low", 168)]
)
def test_sla_targets(priority, hours):
    assert compute_sla_due(T0, priority) == T0 + timedelta(hours=hours)


def test_unknown_priority_is_an_error_not_a_silent_default():
    with pytest.raises(ValueError):
        compute_sla_due(T0, "whenever")


def test_new_urgent_ticket_gets_four_hour_sla(client):
    body = client.post(
        "/tickets", json={"customer_id": 1, "subject": "Outage", "priority": "urgent"}
    ).json()
    created = datetime.fromisoformat(body["created_at"])
    due = datetime.fromisoformat(body["sla_due_at"])
    assert due - created == timedelta(hours=4)


def test_status_and_assignee_filters_combine_with_and(client):
    ids = {t["id"] for t in client.get("/tickets?status=open&assignee=ana").json()}
    assert ids == {1, 3, 8}


def test_priority_filter_is_applied(client):
    ids = {t["id"] for t in client.get("/tickets?priority=urgent").json()}
    assert ids == {1, 6}


def test_status_filter_ignores_case(client):
    ids = {t["id"] for t in client.get("/tickets?status=Open").json()}
    assert ids == {1, 2, 3, 5, 6, 8}
