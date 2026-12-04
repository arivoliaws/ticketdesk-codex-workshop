"""Lab 0: the project has a memory file that tells an agent how to work here."""
from pathlib import Path

import pytest

pytestmark = pytest.mark.lab0

ROOT = Path(__file__).resolve().parent.parent


def _memory_text() -> str:
    parts = []
    for name in ("AGENTS.md",):
        path = ROOT / name
        if path.exists():
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def test_memory_file_exists():
    assert _memory_text().strip(), "create AGENTS.md at the repo root"


def test_memory_has_commands():
    text = _memory_text().lower()
    assert "pytest" in text, "document how to run the tests"
    assert "ruff" in text, "document how to lint"


def test_memory_describes_architecture():
    text = _memory_text().lower()
    for layer in ("api", "service", "repository", "pipeline", "agents"):
        assert layer in text, f"architecture notes should mention the {layer} layer"


def test_memory_has_house_rules():
    text = _memory_text().lower()
    assert "parameter" in text or "placeholder" in text, "state the SQL rule (no string-built SQL)"


def test_memory_is_concise():
    assert len(_memory_text().splitlines()) <= 120, "keep it short; agents read it every session"
