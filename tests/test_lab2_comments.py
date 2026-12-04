"""Lab 2: add comments to tickets (schema -> repository -> service -> API)."""
import pytest

from ticketdesk.db import init_db

pytestmark = pytest.mark.lab2


def test_comments_table_exists_and_init_is_idempotent(conn):
    init_db(conn)
    init_db(conn)
    conn.execute("SELECT id, ticket_id, author, body, created_at FROM comments").fetchall()


def test_add_comment(client):
    resp = client.post("/tickets/1/comments", json={"author": "ana", "body": "Looking into it"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["ticket_id"] == 1
    assert data["author"] == "ana"
    assert data["body"] == "Looking into it"
    assert data["id"] and data["created_at"]


def test_ticket_includes_comments_in_order(client):
    client.post("/tickets/1/comments", json={"author": "ana", "body": "first"})
    client.post("/tickets/1/comments", json={"author": "bo", "body": "second"})
    ticket = client.get("/tickets/1").json()
    assert [c["body"] for c in ticket["comments"]] == ["first", "second"]


def test_ticket_without_comments_has_empty_list(client):
    assert client.get("/tickets/2").json()["comments"] == []


def test_comment_on_missing_ticket_is_404(client):
    assert client.post("/tickets/1/comments", json={"author": "ana", "body": "hi"}).status_code == 201
    resp = client.post("/tickets/9999/comments", json={"author": "ana", "body": "hi"})
    assert resp.status_code == 404
    assert "ticket" in resp.json()["detail"].lower()


@pytest.mark.parametrize("body", ["", "   "])
def test_blank_comment_is_rejected(client, body):
    resp = client.post("/tickets/1/comments", json={"author": "ana", "body": body})
    assert resp.status_code == 422


def test_blank_author_is_rejected(client):
    resp = client.post("/tickets/1/comments", json={"author": "", "body": "hi"})
    assert resp.status_code == 422
