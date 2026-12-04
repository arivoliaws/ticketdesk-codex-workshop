# Lab 1: Debug across files (30 min)

**Skills:** diagnosis before edits, using tests as the goal, minimal fixes · **Check:** `make lab1`

## Scenario

Support has filed four bug reports. Nobody has looked at them yet.

1. "Every ticket's SLA due time is wrong. An *urgent* ticket is due about 72 **minutes** after creation, and so is everything else."
2. "Filtering open tickets assigned to Ana (`/tickets?status=open&assignee=ana`) returns tickets assigned to other people."
3. "The priority filter does nothing. `/tickets?priority=urgent` returns everything."
4. "`/tickets?status=Open` returns the right tickets in the UI but our script that sends `Open` gets garbage."

`make lab1` runs the failing tests that encode these reports. There is more than one root cause
and they live in different files.

## Your mission

Get `make lab1` green **without breaking** `pytest -m baseline`, with the smallest sensible diff.

## Method (practise this, not just the result)

1. **Reproduce:** run `make lab1`. Paste the *failures* (not your theory) to the agent.
2. **Diagnose first.** Ask for root causes and the files involved *before* any edit. Plan mode / read-only.
3. **Challenge the diagnosis:** "What else could explain bug 1? Is there a second cause?" (There is.)
4. **Fix one bug at a time**, rerun tests after each.
5. **Review the diff.** Is anything changed that no test needed?

## Starter prompt (improve it)

> Four tests in `tests/test_lab1_debugging.py` fail. Before changing any code, find the root
> cause of each failure and list the exact files and lines. Group symptoms that share a cause.
> Do not edit yet; propose the smallest fix for each and wait for my go-ahead.

## What good looks like

- The agent separates the SLA bug into **two** causes (config keys vs units) and explains why a silent default hid the first.
- Fixes are small; no unrelated refactors.
- An unknown priority now raises instead of silently defaulting. The agent should *notice* the test demanding this.

## Watch for

- Fixing the symptom in the API layer when the cause is lower down.
- "Fixing" a test instead of the code. (Tests are the spec here.)
- Agent running a broad rewrite of `repository.py`.

## Discussion

- How did giving the agent failing tests change the quality of its first attempt?
- Which prompt wording made it stop and plan rather than start editing?

## Stretch

Ask the agent to add a regression test for each root cause *at the lowest layer that can catch it*.

## Codex in this lab

- Diagnose with `/plan` (or "do not edit yet"). When you agree the plan, restart with `--sandbox workspace-write --ask-for-approval on-request`.
- Review with `git diff`; ask `/review` for a second look.
- Let it run `make lab1` itself, but run it yourself too. Ask it to show the exact command and output.
