# Participant setup: Codex workshop (send 2-3 days before the session)

## Bring

- A laptop with **Python 3.10+**, **git**, and **make** (macOS/Linux, or Windows via WSL).
- **Node.js 18+** if your install method needs it.
- A working login for Codex (your facilitator will confirm the account to use).
- Permission to install a CLI and to reach PyPI and Codex's service from your network.

## Install Codex (CLI)

One of:

```bash
npm i -g @openai/codex
brew install codex
```

Run `codex` once and sign in (ChatGPT account or API key, per your organization's policy). Confirm
with `codex --version`. Codex expects a git repository: `scripts/setup.sh` creates the baseline commit.

## Get the repo ready

```bash
unzip ticketdesk-codex-workshop-participant.zip
cd agentic-coding-workshop
bash scripts/preflight.sh     # checks tools and network
bash scripts/setup.sh         # venv + install + git baseline
source .venv/bin/activate
make progress
```

Expected: baseline tests pass, all six labs unchecked.

## Trust prompts

Codex asks whether to trust the project folder the first time. Say yes **for this repo only**.
Do not use `danger-full-access` on a machine that holds real credentials.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `pip install` fails behind a proxy | Set `HTTPS_PROXY` / use your internal PyPI mirror (`pip config set global.index-url ...`) |
| Codex cannot sign in | Re-run its login flow; confirm your licence is assigned; check the network allowlist |
| `make: command not found` | Use `python -m pytest -q -m labN` instead of `make labN` |
| Windows | Use WSL for the repo and the agent; avoid mixing Windows and WSL paths |
