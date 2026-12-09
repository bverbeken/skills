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
- Python 3.9 or later, which comes with Apple's command line tools.
- "Things URLs" turned on in Things: Settings > General.
- Permission to control Things. macOS asks for it the first time.

## The script

`scripts/things.py` talks to Things through AppleScript and Things links. It never opens the Things database, so it needs no Full Disk Access and also works in the Claude desktop app. `scripts/things.py --help` lists the commands.

It can add a to-do under a heading, but it can't list the headings in a project: AppleScript doesn't show them.

Tests: `python3 add-todo/tests/test_things.py`. They use a fake Things.
