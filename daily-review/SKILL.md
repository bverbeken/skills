---
name: daily-review
description: Walk through today's Daily Review project in Things3, one step per message, and check off each step in Things as soon as it is done. Use when the user says "daily review", "doe mijn daily review", "/daily-review", or asks to continue the review.
---

Today's Daily Review is a project in Things3. Each open to-do in it is one step. The steps and their instructions live in Things, not in this skill. Things is also the record of progress: a run that stops halfway picks up at the first open step.

Reach Things with `"${CLAUDE_SKILL_DIR}/../add-todo/scripts/things.py"`, called `things.py` below. `things.py --help` lists every command, for example `tagged`, `stuck`, `move`, `cancel` and `order`; the notes of a step rely on them.

1. **Get the steps.** Run `things.py todos "Daily Review" --notes`. It prints the open to-dos in Things order, each with its notes indented below it. It skips the repeating template, so this is today's copy.
   - `No open project`: say there is no Daily Review for today and stop.
   - `More than one project`: an older copy is still open. Ask which one to do, then use its id.
   - No to-dos: go to step 5.

2. **Do the first open step.**
   - Notes present: follow them. They may name a script, a skill or a question to ask.
   - No notes: work out from the title what the step means and propose what to do.

   Show only what the user has to decide, in a few lines. Leave out summaries and background. When the step needs nothing from the user, do it and move on.

3. **Check it off** with `things.py done <id>` as soon as the step is done, before the next one. When the user says to skip a step, check it off too.

4. **Next step.** Go back to step 2 with the next to-do from the list. Read the list again only when the user changed the Daily Review in Things.

5. **Close the project.** When the last step is checked off, check off the project itself with `things.py done "Daily Review"` (or its id), and say the review is done. It refuses while a to-do is still open: then go back to step 1.

Each message names the step and how many are left, for example `email (1 of 13)`.
