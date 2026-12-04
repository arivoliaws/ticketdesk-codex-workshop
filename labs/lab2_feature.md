# Lab 2: Build a feature across layers (40 min)

**Skills:** planning, multi-file changes, following conventions, tests and docs together · **Check:** `make lab2`

## Scenario

Product wants **comments on tickets** so agents can leave notes. This touches every layer.

### Requirements

- `POST /tickets/{id}/comments` with `{"author": str, "body": str}` returns **201** and the comment: `id`, `ticket_id`, `author`, `body`, `created_at` (UTC ISO-8601).
- `GET /tickets/{id}` now includes `"comments": [...]`, oldest first (an empty list when there are none).
- Commenting on a missing ticket is **404** with a message mentioning the ticket.
- Blank (empty or whitespace-only) `author` or `body` is **422**.
- Existing databases must keep working: `init_db` is idempotent and creates the new table if missing.
- Follow the repo's layering: **SQL only in `repository.py`**, rules in `service.py`, HTTP in `api.py`.
- Update the **API table in `README.md`**.

## Method

1. **Plan first.** Ask the agent for a plan that lists each file it will change and why. Reject plans that put SQL in the API layer or skip the schema.
2. **Approve, then implement** in small steps: schema, repository, service, API.
3. **Tests drive it:** run `make lab2` after each layer to watch failures turn green.
4. **Close the loop:** ask the agent to update `README.md` and to re-run `make test`.

## Starter prompt (improve it)

> Implement ticket comments per the requirements in `labs/lab2_feature.md`. Read
> `tests/test_lab2_comments.py` first; it is the acceptance test. Respect the layering rules in
> `AGENTS.md`. Show me your plan (files and functions) before editing. When done, run
> `make test` and update the API table in `README.md`.

## What good looks like

- The plan names five-ish files and the diff matches it.
- `make lab2` and `pytest -m baseline` are green; `make lint` is clean.
- No new dependencies. Validation lives in the service (so agents/tools also benefit), not only in the API model.

## Watch for

- Comments inserted via f-strings.
- Forgetting `ORDER BY` (ordering bugs hide until a second comment is added).
- Updating the code but not the README.

## Discussion

- Where did your plan need correcting? What did that tell you about the context the agent was missing?
- Would an `AGENTS.md` rule have saved a round trip?

## Stretch

Add `comment_count` to `GET /tickets` results **without introducing an N+1 query**.

## Codex in this lab

- Plan first, then implement one layer at a time.
- After implementing, run `/review` (or `codex review` in a shell) and compare its findings with your own.
- **Parallel attempt:** `git worktree add ../lab2-alt`, start Codex there with a different prompt (for example "validate in the service, not the API model"), then compare the two diffs.
