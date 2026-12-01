---
name: remind-me
description: "One-line recap of this session and whether it can be closed"
effort: low
disable-model-invocation: true
---

The user is coming back to this session after a break and has forgotten what it was about.

First, make sure mnemon has the important bits of this session:
Without mnemon, skip these steps and leave out the Memory line.

1. Pick the facts from this session worth keeping (decisions, user preferences, findings, open follow-ups). If there are none, skip to the reply.
2. Run `mnemon recall "<keywords>" --limit 5` to see which of them are already stored.
3. Store only what is missing, following the mnemon remember rules (one sub-agent, not several).

Then reply with exactly three short lines, nothing else:

1. **About:** one very short sentence (max ~15 words) saying what this session was about and where it ended.
2. **Memory:** `saved <n> new`, `already saved`, or `nothing to save`.
3. **Close?** `Yes` or `No`, plus a few words why. Say `No` only if something is unfinished: uncommitted or unpushed changes, a running task or loop, an open question waiting for the user, a next step we agreed on but did not do, or a memory write that failed. If the session edited files, run `git status` first to check.

Plain English. No headers, no extra text.
