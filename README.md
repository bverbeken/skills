# skills

Claude Code skills I use. 

| Skill | What it does |
|---|---|
| [add-todo](add-todo/) | Write `(todo: …)` anywhere in a message and Claude adds it to the right Things3 project, then carries on. `(todo today: …)` sets a day. |
| [archive](archive/) | Archive the session you are in, from the keyboard. Only in the Claude desktop app. `/archive`. |
| [conference-notes](conference-notes/) | Live note-taking during conference talks: type short notes and snap slides from your phone, get structured Markdown notes. |
| [copy-formatted](copy-formatted/) | Copy a reply or any part of the conversation to the macOS clipboard as rich text and Markdown, ready to paste. `/copy-formatted this response`. |
| [copy-next-prompt](copy-next-prompt/) | Write a prompt for the next step you agreed on and copy it to the macOS clipboard, so you can `/clear` and paste it into a fresh session. `/copy-next-prompt`. |
| [development](development/) | From an issue to a draft PR: asks you every open decision, builds the change test-first in its own worktree, and opens a draft PR. |
| [remind-me](remind-me/) | Three-line recap of a session when you come back to it: what it was about, whether its memory is saved, and whether you can close it. `/remind-me`. |
| [review](review/) | A full code review: eleven checks in parallel (tests, spec, bugs, performance, style, comments, refactoring, architecture, consumers, dependencies, description) and a GO / NO GO verdict. Never posts. |
| [daily-review](daily-review/) | Walk through your Daily Review project in Things3 one step per message. The steps and their instructions live in Things; each step is checked off as soon as it is done, so you can stop and pick up later. `/daily-review`. |
| [second-brain/find-in-vault](second-brain/skills/find-in-vault/) | Find places in a notes vault by a `vault-ref` name in their frontmatter instead of a hard-coded path, so skills keep working when you move folders. |

## Install

The repo is one Claude Code plugin, `bver`:

```
/plugin marketplace add bverbeken/skills
/plugin install bver@bverbeken-skills
```

The skills get the prefix `bver:`, for example `/bver:review 142` or `/bver:add-todo`. Saying "review 142" works too.

You used the `review` or `second-brain` plugin, or linked the skills into `~/.claude/skills/` before? Uninstall the plugin (`/plugin uninstall second-brain@bverbeken-skills`) or delete those links first.
