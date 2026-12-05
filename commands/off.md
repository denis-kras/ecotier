---
description: Pause standing delegation in this session, or for one request if you type it after the command
disable-model-invocation: true
argument-hint: "[a request to run once without delegation]"
---

The user ran `/ecotier:off`. What they typed after the command: "$ARGUMENTS"

**If nothing was typed after the command:** standing delegation is paused in this session, starting
now and until the user runs `/ecotier:on`. While it is paused, do the work yourself at the
session model. Do not spawn subagents to route work to cheaper tiers, and do not offer to. If a
later message explicitly asks for a subagent, do that one request as asked. Reply with one short
line saying it is paused and that `/ecotier:on` turns it back on. Do nothing else.

**If something was typed after the command:** that text is the user's request. Carry it out now,
yourself, at the session model, without spawning subagents to route work to cheaper tiers. This
covers that one request only; standing delegation applies again from the user's next message. Say
so in one short line, then do the work.

This affects only the current session. It changes no file, and the user's rules file stays as it is.
