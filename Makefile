.PHONY: setup test lint run pipeline lab0 lab1 lab2 lab3 lab4 lab5 progress

setup:
	python3 -m venv .venv
	.venv/bin/pip install -q -e ".[dev]"

test:
	python -m pytest -q

lint:
	ruff check src tests

run:
	uvicorn ticketdesk.api:create_app --factory --reload

pipeline:
	python -m ticketdesk.pipeline.run data/sample_tickets.csv

lab0 lab1 lab2 lab3 lab4 lab5:
	python -m pytest -q -m $@

progress:
	@for l in lab0 lab1 lab2 lab3 lab4 lab5; do \
	  if python -m pytest -q -m $$l >/dev/null 2>&1; then echo "[x] $$l"; else echo "[ ] $$l"; fi; \
	done
