# skills

Claude Code skills I use. 

| Skill | What it does |
|---|---|
| [add-todo](add-todo/) | Write `(todo: …)` anywhere in a message and Claude adds it to the right Things3 project, then carries on. `(todo today: …)` sets a day. |
| [conference-notes](conference-notes/) | Live note-taking during conference talks: type short notes and snap slides from your phone, get structured Markdown notes. |
| [copy-formatted](copy-formatted/) | Copy a reply or any part of the conversation to the macOS clipboard as rich text and Markdown, ready to paste. `/copy-formatted this response`. |
| [copy-next-prompt](copy-next-prompt/) | Write a prompt for the next step you agreed on and copy it to the macOS clipboard, so you can `/clear` and paste it into a fresh session. `/copy-next-prompt`. |
| [development](development/) | From an issue to a draft PR: asks you every open decision, builds the change test-first in its own worktree, and opens a draft PR. |
| [remind-me](remind-me/) | Three-line recap of a session when you come back to it: what it was about, whether its memory is saved, and whether you can close it. `/remind-me`. |
| [review](review/) | A full code review: eleven checks in parallel (tests, spec, bugs, performance, style, comments, refactoring, architecture, consumers, dependencies, description) and a GO / NO GO verdict. Never posts. |
| [second-brain/find-in-vault](second-brain/skills/find-in-vault/) | Find places in a notes vault by a `vault-ref` name in their frontmatter instead of a hard-coded path, so skills keep working when you move folders. |

## Install

Clone the repo and link the skill folders you want into `~/.claude/skills/`:

```bash
git clone https://github.com/bverbeken/skills.git ~/skills
mkdir -p ~/.claude/skills
for skill in ~/skills/add-todo ~/skills/conference-notes ~/skills/copy-formatted ~/skills/copy-next-prompt ~/skills/remind-me ~/skills/development/skills/* ~/skills/review/skills/*; do
  ln -sfn "$skill" ~/.claude/skills/
done
```

Link all of `review/skills/` together: the review skills need each other. The development skills need the review skills.

To update, run `git pull` in `~/skills`, then the loop again: it links skills that are new and leaves the others as they are.

You used the `review` plugin or copied the skills before? Run `/plugin uninstall review@bverbeken-skills`, or delete the copied skill folders from `~/.claude/skills/`, before you link.

`second-brain` is a Claude Code plugin:

```
/plugin marketplace add bverbeken/skills
/plugin install second-brain@bverbeken-skills
```
