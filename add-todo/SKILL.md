---
name: add-todo
description: "`(todo: …)` or `(todo today: …)` anywhere in a message, even one about something else → add a to-do to the right Things3 project. Also use when the user asks to add a to-do or task to Things."
---

Add the to-do right away, then carry on with the rest of the user's message. Ask nothing first.

Reach Things with `"${CLAUDE_SKILL_DIR}/scripts/things.py"`, called `things.py` below. `--help` shows every command and option.

1. **Read the marker.** The text after the colon is the to-do. A word between "todo" and the colon sets when:

   | Marker | `--when` |
   |---|---|
   | `(todo: …)` | none (Anytime) |
   | `(todo today: …)` | `today` |
   | `(todo tomorrow: …)`, `(todo evening: …)`, `(todo someday: …)` | that word |
   | `(todo 2026-10-20: …)`, `(todo friday: …)` | that date as `YYYY-MM-DD` |

2. **Pick the project.** Get the projects with `things.py projects`, then the to-dos of the likely candidates in one call: `things.py todos <project> <project>`. Choose the project whose to-dos are closest to this one. Use the current conversation to fill in what the short note means. If no project fits, leave out `--project` so it lands in the Inbox.

3. **Look for a duplicate.** If a to-do in that project already covers it, add nothing.

4. **Add it** with `things.py add "<title>" --project <id>`. Done when it prints `added`. On an error, report what it says instead of adding again: the to-do may already be in Things. Write the title as a short action in the user's words. When the to-do has a time, start the title with it in 24-hour format, for example `17:30 Pick up Willem at football`. Put context from the conversation that they will need later in `--notes`, for example which file or skill it is about. When the user names a heading, pass it with `--heading`; Things ignores a heading it doesn't know, so use their exact name.

5. **Report in one line**, for example: `Added "Renew passport" to Home, on Today.` For a duplicate, name the existing to-do.
