# add-todo

A thought comes up while you're working on something else. Write `(todo: …)` anywhere in your message, and Claude adds it to Things3 and carries on with the rest of the message.

```
The tests pass now. (todo: renew passport) Can you open the PR?
```

Claude picks the Things3 project whose to-dos are closest to the new one, skips it when a to-do already covers it, and reports in one line:

```
Added "Renew passport" to Home.
```

## Use

| Marker | When |
|---|---|
| `(todo: …)` | Anytime |
| `(todo today: …)` | Today |
| `(todo tomorrow: …)`, `(todo evening: …)`, `(todo someday: …)` | that day or list |
| `(todo friday: …)`, `(todo 2026-10-20: …)` | that date |

You can also just ask Claude to add a to-do to Things.

## Needs

- [Things3](https://culturedcode.com/things/) on macOS.
- The [things-mcp](https://github.com/hald/things-mcp) server, registered as `things`, for example: `claude mcp add things -s user -- uvx things-mcp`.
