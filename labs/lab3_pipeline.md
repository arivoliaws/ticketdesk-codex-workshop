# Lab 3: Fix and refactor the data pipeline (30 min)

**Skills:** reading logs/data, fixing behaviour then refactoring under test, data-quality rules · **Check:** `make lab3`

## Scenario

The nightly import (`make pipeline`) crashes on the first bad row. After it is "fixed" by
skipping errors, the numbers are still wrong. Data engineering asks you to make it correct
and maintainable.

Business rules are in the docstring of `src/ticketdesk/pipeline/transform.py`. In short: bad rows
are **quarantined with a reason, never fatal**; timestamps become **UTC**; duplicates keep the
**latest** update.

## Part A: Fix behaviour (15 min)

1. Run `make pipeline` and read the traceback. Give it to the agent along with `data/sample_tickets.csv`.
2. Ask the agent to list **every** way the current code violates the documented rules, using the CSV rows as evidence (there are three; one interacts with another).
3. Fix, then run `make lab3`. Seven tests describe the expected output.

> Hint for the facilitator's debrief: two duplicate rows only resolve correctly once time zones are handled correctly. Did the agent notice the interaction or fix them separately?

## Part B: Refactor under test (15 min)

`clean_records` is one long function. With the behaviour tests green, ask the agent to split it
into small, named, individually testable functions. `test_transform_functions_are_small` encodes the goal.

Rules: behaviour must not change (`make lab3` stays green); **tests first, then structure**.

## Starter prompts (improve them)

> Run `make pipeline` and diagnose the failure. Compare `clean_records` against the rules in
> its docstring and the rows in `data/sample_tickets.csv`. List every violation with the row
> that proves it. Don't edit until I confirm.

> Refactor `pipeline/transform.py` so no function exceeds 25 lines. Keep behaviour identical:
> `pytest tests/test_lab3_pipeline.py` must stay green after each step. Commit-sized steps.

## What good looks like

- Rejected rows carry a human-readable `reason`.
- `updated_at` is always `+00:00` ISO-8601.
- Re-running the pipeline does not duplicate rows (`test_end_to_end_is_idempotent`).
- Small functions with clear names (parse, normalise, validate, de-duplicate).

## Watch for

- `except Exception: pass`. That hides the bug and fails the "reason" requirement.
- Refactoring *before* the behaviour tests are green.
- Changing the CSV to make the tests pass.

## Discussion

- When is it right to ask an agent to refactor, and what is the safety net?
- How would you review a refactor you did not write?

## Stretch

Have the agent write a property-style test: for any shuffle of the input rows, `clean_records(...).good` is the same set.

## Codex in this lab

- Commit after Part A. If the refactor in Part B goes wrong, `git restore .` and retry with a smaller step.
- Quick non-interactive question without opening the TUI: `codex exec --sandbox read-only "Explain how T-1002's duplicates resolve in clean_records"`.
- Ask it to explain the dedupe/timezone interaction *before* it edits.
