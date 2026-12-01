---
name: add-todo
description: "`(todo: …)` or `(todo today: …)` anywhere in a message, even one about something else → add a to-do to the right Things3 project. Also use when the user asks to add a to-do or task to Things."
---

Add the to-do right away, then carry on with the rest of the user's message. Ask nothing first.

1. **Read the marker.** The text after the colon is the to-do. A word between "todo" and the colon sets when:

   | Marker | `when` |
   |---|---|
   | `(todo: …)` | none (Anytime) |
   | `(todo today: …)` | `today` |
   | `(todo tomorrow: …)`, `(todo evening: …)`, `(todo someday: …)` | that word |
   | `(todo 2026-10-20: …)`, `(todo friday: …)` | that date as `YYYY-MM-DD` |

2. **Pick the project.** Get the projects with `mcp__things__get_projects`, then the to-dos of the likely candidates with `mcp__things__get_todos`. Choose the project whose to-dos are closest to this one. Use the current conversation to fill in what the short note means. If no project fits, leave out `list_title` so it lands in the Inbox.

3. **Look for a duplicate.** If a to-do in that project already covers it, add nothing.

4. **Add it** with `mcp__things__add_todo`. Write the title as a short action in the user's words. Put context from the conversation that they will need later in `notes`, for example which file or skill it is about.

5. **Report in one line**, for example: `Added "Renew passport" to Home, on Today.` For a duplicate, name the existing to-do.
