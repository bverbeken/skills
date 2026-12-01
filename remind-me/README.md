# remind-me

You come back to a terminal tab after a break and forget what that session was about. Can you close it, or is something still unfinished?

`/remind-me` answers in three lines:

```
About: Started a blog post on small skills; the outline is agreed.
Memory: saved 2 new
Close? Yes, nothing unfinished.
```

It says `Close? No` when something is still open: uncommitted or unpushed changes, a running task, a question waiting for you, or a next step you agreed on but didn't do.

Before it answers, it saves the facts from the session that are worth keeping and aren't in memory yet.

## Use

`/remind-me`. Claude only runs it when you type it.

## Needs

- [mnemon](https://github.com/mnemon-dev/mnemon), optional. Without it, the skill skips the memory step and the Memory line.
- git, to check for uncommitted changes.
