---
name: add-endpoint
description: Use when adding or changing an HTTP endpoint in the TicketDesk API. Do not use for pipeline or agent-only changes.
---

# Add an endpoint to TicketDesk

Follow the layers in order. Never put SQL in `api.py` or business rules in `repository.py`.

1. **Test first.** Add a failing test in `tests/` using the `client` fixture (see `tests/conftest.py`).
2. **Repository.** If new data access is needed, add a function in `src/ticketdesk/repository.py`. Use `?` placeholders only.
3. **Service.** Put validation and rules in `src/ticketdesk/service.py`. Raise `ValueError` for invalid input and `LookupError` for missing things.
4. **API.** Add a thin route in `src/ticketdesk/api.py` that calls the service through `call(...)`.
5. **Docs.** Add a row to the API table in `README.md`.
6. **Verify.** Run `python -m pytest -q` and `ruff check src tests`. Report the results.

Done means: new test passes, all baseline tests pass, lint clean, README updated.
