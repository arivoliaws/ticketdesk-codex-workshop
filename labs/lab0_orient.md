# Lab 0: Orient and brief your agent (20 min)

**Skills:** exploring an unfamiliar repo safely, writing project memory · **Check:** `make lab0`

## Scenario

You have just joined the team that owns TicketDesk. You have never seen this code. Instead of
reading every file yourself, you will make the agent your guide, then write down what it learned
so that every future session (yours and your teammates') starts informed.

## Part A: Explore (10 min), read-only

Start the agent in **read-only / plan behaviour** so it cannot edit anything yet.

Try these, one at a time, and judge the answers against the code:

1. *"Give me a 10-line architecture overview of this repo. Which layer is allowed to talk to SQLite?"*
2. *"Trace `POST /tickets` end to end. List each file and function it touches, in order."*
3. *"Where is the SLA due date calculated, and what test would you write to prove it?"*
4. *"Which parts of this codebase look risky or inconsistent? Cite file and line."* (Keep the list; Labs 1, 3 and 4 will use some of it.)

Notice: Did the agent open files itself? Did it cite real lines? Did it hallucinate a file? Correct it once and watch how it recovers.

## Part B: Write the project memory (10 min)

Ask the agent to create the repo's instruction file, then **edit it down yourself**.

> Create `AGENTS.md` at the repo root for future coding agents. Include: (1) exact commands to
> set up, run tests, run one lab's tests, lint, and run the API; (2) the architecture layers
> (api, service, repository, pipeline, agents) and the rule for what each may do; (3) house
> rules: SQL must use parameter placeholders, never string-built queries; every behaviour change
> needs a test; no new dependencies without asking; (4) any gotchas you found. Keep it under 80
> lines. Do not invent commands: verify each one by running it.

## What good looks like

- The file is short, factual and every command in it works.
- It states **rules** (what must always be true), not a tour of the code.
- `make lab0` passes.

## Discussion

- What belongs in project memory versus in a one-off prompt?
- Who reviews changes to this file? (Treat it like code.)
- What did the agent get wrong in Part A, and would a line in the memory file have prevented it?

## Stretch

Add a nested instruction file inside `src/ticketdesk/pipeline/` with rules that only apply there
(for example: "never raise on bad rows; quarantine them"). Observe when the agent picks it up.

## Codex in this lab

- Start read-only: `codex --sandbox read-only`. If Codex says it cannot write, that is the sandbox working.
- Ask it to create `AGENTS.md` (use `/init` if your build offers it), then cut the draft down yourself.
- Codex builds its instruction chain once per session, from the repo root down to your working directory. **Restart `codex`** after editing, then ask *"What instructions did you load?"* to prove the file is picked up.
- `/status` shows the active model, sandbox and approval settings.
