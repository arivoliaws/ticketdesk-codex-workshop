import pytest
from fastapi.testclient import TestClient

from ticketdesk.api import create_app
from ticketdesk.db import get_connection, init_db
from ticketdesk.seed import seed_demo


@pytest.fixture
def empty_conn():
    conn = get_connection(":memory:")
    init_db(conn)
    yield conn
    conn.close()


@pytest.fixture
def conn(empty_conn):
    seed_demo(empty_conn)
    return empty_conn


@pytest.fixture
def client(conn):
    return TestClient(create_app(conn))
