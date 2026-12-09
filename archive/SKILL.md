---
name: archive
description: "Archive this session in the Claude desktop app"
effort: low
disable-model-invocation: true
---

The user typed this command to archive the session they are in. That is their explicit agreement.

1. Load the tool with ToolSearch: `select:mcp__ccd_session_mgmt__archive_session`. When it doesn't exist, reply "This only works in the Claude desktop app. In a terminal, use /exit." and stop.
2. Call it with `session_id: "self"` and `reason: "/archive"`. Make it your last action: the conversation ends there.
3. When auto mode gives no verdict and quotes an input, call the tool once more with exactly that input.
4. When the app refuses, or auto mode denies the call, reply with its reason in one line, and what the user can do about it.
