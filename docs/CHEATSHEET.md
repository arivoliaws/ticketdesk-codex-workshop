# Codex cheat sheet

Features evolve quickly: confirm with `codex --help`, in-app help and the
[official docs](https://developers.openai.com/codex).

## Sessions and safety

| Need | How |
|------|-----|
| Start | `codex` in the repo root |
| Sandbox | `--sandbox read-only \| workspace-write \| danger-full-access` (use the first two) |
| Approvals | `--ask-for-approval untrusted \| on-request \| never`, or `approval_policy` in config |
| Read-only exploration | `codex --sandbox read-only`, or `/plan` |
| Allow edits | `codex --sandbox workspace-write --ask-for-approval on-request` |
| Status | `/status` |
| Continue earlier work | `codex resume`; branch a session with `codex fork` |
| Undo | `git restore .` (commit between steps) |

`--full-auto` is no longer supported: use `--sandbox workspace-write` instead.

## Memory and configuration

| Need | How |
|------|-----|
| Project memory | `AGENTS.md`. Codex reads `~/.codex/AGENTS.md`, then each `AGENTS.md` from the repo root down to the working directory, concatenated (closer files win). Rebuilt once per session: restart after edits |
| Size limit | 32 KiB by default (`project_doc_max_bytes`) |
| Config | `~/.codex/config.toml`; project overrides in `.codex/config.toml` (loaded only for trusted projects) |
| One-off override | `codex --config key=value`, or `--model` |
| Profiles | `~/.codex/<name>.config.toml`, then `codex --profile <name>` |

## Extending it

| Feature | What it is | Where |
|---------|------------|-------|
| Skills | Reusable instructions; implicit match or explicit `$name` / `/skills` | `.agents/skills/<name>/SKILL.md` (repo), `~/.agents/skills` (user) |
| MCP | Connect external tools and data | `[mcp_servers.<name>]` in `config.toml`; `codex mcp` |
| Review | Review of uncommitted changes, a branch diff or a commit | `/review`, `codex review` |
| Parallel work | Separate checkouts per task | `git worktree add ../task-b` |

## Headless / CI

```bash
codex exec --sandbox read-only "review this diff for bugs"
codex exec --json "summarize the repo" | jq               # event stream
codex exec "extract metadata" --output-schema schema.json -o out.json
codex exec "review for races" && codex exec resume --last "fix what you found"
```

`codex exec` is read-only by default; add `--sandbox workspace-write` to allow edits. It needs a git
repo (or `--skip-git-repo-check`). Keep API keys out of jobs that run repository code.

## Prompt pattern

> **Goal:** the outcome in one sentence. **Context:** files/tests to read first.
> **Constraints:** layering, no new deps, SQL parameters only. **Done when:** exact commands that must pass.
> **Ask first:** "Show your plan before editing."

## Habits worth keeping

- Put the failing test in the prompt; it is the best spec you have.
- Diagnose in read-only, then edit in `workspace-write`. Re-plan when something goes sideways.
- Commit between steps. Review every diff.
