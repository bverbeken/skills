# daily-review

Do your Daily Review in Claude instead of clicking through it in Things3.

You keep a repeating project "Daily Review" in Things3. Each to-do in it is one step, for example "email" or "Things Inbox". Things makes a copy of the project every day.

`/daily-review` walks through today's copy, one step per message:

- It follows the notes of the to-do. Write the instructions for a step there, in Things.
- A step without notes: Claude works out from the title what it means and proposes something.
- Each step is checked off in Things as soon as it is done. Close Claude halfway, and your phone shows which steps are left. The next run starts at the first open step.

## Needs

The [add-todo](../add-todo/) skill from this repo: this skill reaches Things through its script. See its README for what that script needs.
