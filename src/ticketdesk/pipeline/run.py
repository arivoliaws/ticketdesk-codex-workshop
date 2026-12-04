"""Run the whole pipeline: python -m ticketdesk.pipeline.run data/sample_tickets.csv"""
from __future__ import annotations

import sqlite3
import sys

from .. import db
from .ingest import read_csv
from .load import load_tickets
from .transform import clean_records


def run_pipeline(conn: sqlite3.Connection, csv_path: str) -> dict:
    rows = read_csv(csv_path)
    cleaned = clean_records(rows)
    loaded = load_tickets(conn, cleaned.good)
    return {"loaded": loaded, "rejected": cleaned.rejected}


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m ticketdesk.pipeline.run <file.csv>")
    conn = db.get_connection()
    db.init_db(conn)
    report = run_pipeline(conn, sys.argv[1])
    print(f"loaded={report['loaded']} rejected={len(report['rejected'])}")
    for item in report["rejected"]:
        print(f"  rejected {item['ref']}: {item['reason']}")


if __name__ == "__main__":
    main()
