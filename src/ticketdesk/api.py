"""HTTP API (FastAPI). Thin layer: validate input, call the service, map errors."""
from __future__ import annotations

import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from . import db, service


class TicketIn(BaseModel):
    customer_id: int
    subject: str
    body: str = ""
    priority: str = "normal"


class AssignIn(BaseModel):
    assignee: str


def create_app(conn: sqlite3.Connection | None = None) -> FastAPI:
    app = FastAPI(title="TicketDesk")
    database = conn or db.get_connection()
    db.init_db(database)

    def call(fn, *args, **kwargs):
        try:
            return fn(database, *args, **kwargs)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/tickets", status_code=201)
    def create_ticket(payload: TicketIn):
        return call(
            service.create_ticket,
            payload.customer_id,
            payload.subject,
            payload.body,
            payload.priority,
        )

    @app.get("/tickets")
    def list_tickets(
        status: str | None = None, assignee: str | None = None, priority: str | None = None
    ):
        return call(service.list_tickets, status=status, assignee=assignee, priority=priority)

    @app.get("/tickets/search")
    def search_tickets(q: str):
        from . import repository

        return repository.search_tickets(database, q)

    @app.get("/tickets/{ticket_id}")
    def get_ticket(ticket_id: int):
        return call(service.get_ticket, ticket_id)

    @app.patch("/tickets/{ticket_id}/assign")
    def assign_ticket(ticket_id: int, payload: AssignIn):
        return call(service.assign_ticket, ticket_id, payload.assignee)

    @app.post("/tickets/{ticket_id}/close")
    def close_ticket(ticket_id: int):
        return call(service.close_ticket, ticket_id)

    @app.get("/reports/board")
    def board():
        return call(service.board)

    return app
