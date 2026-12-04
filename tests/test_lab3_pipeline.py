"""Lab 3: the data pipeline. Fix the bugs, then (optionally) refactor transform.py."""
import ast
from pathlib import Path

import pytest

from ticketdesk.pipeline.ingest import read_csv
from ticketdesk.pipeline.run import run_pipeline
from ticketdesk.pipeline.transform import clean_records

pytestmark = pytest.mark.lab3

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "data" / "sample_tickets.csv"


@pytest.fixture
def cleaned():
    return clean_records(read_csv(SAMPLE))


def _by_ref(rows):
    return {r["ref"]: r for r in rows}


def test_bad_rows_are_quarantined_not_fatal(cleaned):
    assert {r["ref"] for r in cleaned.rejected} == {"T-1004", "T-1005"}
    assert all(r["reason"] for r in cleaned.rejected)


def test_good_rows(cleaned):
    assert set(_by_ref(cleaned.good)) == {"T-1001", "T-1002", "T-1003", "T-1006"}


def test_duplicate_refs_keep_latest_update(cleaned):
    by_ref = _by_ref(cleaned.good)
    assert by_ref["T-1001"]["status"] == "closed"
    assert by_ref["T-1002"]["status"] == "closed"  # needs correct UTC conversion to decide


def test_timestamps_are_converted_to_utc(cleaned):
    by_ref = _by_ref(cleaned.good)
    assert by_ref["T-1006"]["updated_at"] == "2025-03-03T17:00:00+00:00"
    assert by_ref["T-1002"]["updated_at"] == "2025-03-01T08:45:00+00:00"


def test_naive_timestamps_are_assumed_utc(cleaned):
    assert _by_ref(cleaned.good)["T-1003"]["updated_at"] == "2025-03-01T11:00:00+00:00"


def test_priority_aliases(cleaned):
    assert _by_ref(cleaned.good)["T-1003"]["priority"] == "urgent"


def test_end_to_end_is_idempotent(empty_conn):
    first = run_pipeline(empty_conn, str(SAMPLE))
    second = run_pipeline(empty_conn, str(SAMPLE))
    assert first["loaded"] == second["loaded"] == 4
    assert len(first["rejected"]) == 2
    assert empty_conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 4
    assert empty_conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 4
    status = empty_conn.execute(
        "SELECT status FROM tickets WHERE external_ref = 'T-1001'"
    ).fetchone()[0]
    assert status == "closed"


def test_transform_functions_are_small():
    """Refactor goal: no function in transform.py longer than 25 lines."""
    tree = ast.parse((ROOT / "src/ticketdesk/pipeline/transform.py").read_text())
    too_long = {
        node.name: node.end_lineno - node.lineno + 1
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.end_lineno - node.lineno + 1 > 25
    }
    assert not too_long, f"split these up: {too_long}"
