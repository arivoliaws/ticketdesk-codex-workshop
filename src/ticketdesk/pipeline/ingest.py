"""Stage 1: read raw rows from a CSV export."""
from __future__ import annotations

import csv
from pathlib import Path


def read_csv(path: str | Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))
