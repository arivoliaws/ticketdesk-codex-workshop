# Lab 6 (stretch): Make it a team practice (20 min, pick one)

Labs 0 to 5 were about you and the agent. This lab is about making good habits repeatable for a
whole team. Pick **one** track. Assets are in [`lab6_assets/`](lab6_assets/).

## Track A: Package a workflow as a skill

Copy `lab6_assets/skills/add-endpoint/` to `.agents/skills/add-endpoint/`. Ask for a small new
endpoint (for example `GET /tickets/{id}/sla`). Does Codex select the skill on its own from its
`description`, or only when you type `$add-endpoint` (or pick it with `/skills`)? Edit the
description until it triggers when it should and not otherwise.

## Track B: Config, sandbox and approvals

`AGENTS.md` asks; sandbox and approval settings enforce. Read `lab6_assets/config.example.toml`,
then try a project-scoped `.codex/config.toml` (loaded only for trusted projects). Check with
`/status`. Decide which settings your team should standardise, and which belong in a user-level
profile instead (`codex --profile <name>`). Confirm key names against the config reference.

## Track C: Headless review in CI

```bash
bash scripts/ci_review.sh origin/main
```

This runs `codex exec --sandbox read-only` against a diff. Read `lab6_assets/github-workflow.example.yml`:
one job with read-only permissions generates the review; nothing that runs repository code holds
the API key. Try `--json` and `--output-schema` with `-o` for machine-readable results, and the
two-stage `codex exec "review ..."` then `codex exec resume --last "fix ..."` pattern.

## Track D: Connect data with MCP

Run `make pipeline` to create `ticketdesk.db`. Add a `[mcp_servers.<name>]` table (see the example
file) for a SQLite MCP server your organization approves, **read-only**. Use `codex mcp` to list
servers and `/mcp` inside a session. Ask business questions ("which customer has the most urgent
open tickets?"), then compare with having Codex write a script. Which is easier to audit?

## Track E: Parallel work and resuming

Create two worktrees (`git worktree add ../a`, `../b`), give each its own task, and run Codex in
both. Practise `codex resume` and `codex fork`. When is a fork better than a new session?

## Debrief

- What is the smallest guardrail that would have prevented the worst mistake you saw today?
- What goes into your team's shared `AGENTS.md` next week?
