# Lab 4: SQL safety and performance (25 min)

**Skills:** using the agent as a reviewer, then as a fixer; verifying non-functional fixes · **Check:** `make lab4`

## Scenario

Security flagged the search endpoint, and the dashboard (`GET /reports/board`) is slow with many
tickets. You will audit first, then fix.

## Part A: Audit (10 min), read-only

> Audit `src/ticketdesk/repository.py` for SQL-injection risks, N+1 query patterns and missing
> indexes. For each finding give: file and line, severity, a one-line exploit or cost
> explanation, and the fix you would make. Do not edit.

Compare the agent's list with `tests/test_lab4_sql.py`. Did it find all of them? Did it report
anything that is *not* actually a problem (for example `update_ticket` builds SQL from field
names: is that safe? why?). Judge each claim.

## Part B: Fix (15 min)

Fix what the tests describe:

- `search_tickets` must use **parameters**. A search for `' OR '1'='1` finds nothing, `can't` works, and `%` is treated literally (think `LIKE ... ESCAPE`).
- `list_tickets_with_customer` must run a **constant number** of queries (use a JOIN).
- Lookups by `status` and `assignee` must use an **index**.

## Starter prompt (improve it)

> Fix the findings we agreed on. Use parameter placeholders only. Do not sanitize by stripping
> or escaping quotes yourself. Add or adjust tests where needed. After each fix, run
> `make lab4` and `pytest -m baseline`.

## What good looks like

- Zero f-strings containing user input in SQL.
- The query count test passes because of a JOIN, not because of caching.
- The index is created idempotently so existing databases pick it up.

## Watch for

- "Escaping quotes" as a fix (the classic wrong answer).
- A new index that nothing uses. The test checks the query plan.
- Over-eager rewrites of unrelated queries.

## Discussion

- The agent's audit vs. your own reading: what did each catch?
- How do you *prove* a performance or security fix? What did the test measure?

## Stretch

Ask the agent to write a one-page threat note for the API: every place user input reaches SQL or a shell, and how it is handled.

## Codex in this lab

- Audit in `--sandbox read-only`; fix in `workspace-write`.
- After fixing, run `codex review` on the uncommitted changes and see whether it flags anything you missed.
- Ask it to explain why `update_ticket` is (or is not) injectable.
