# Model routing: standing delegation

I want work delegated to cheaper model tiers without having to ask per task. This file is my
standing request to do that, in every project.

- A task request is also the delegation request. "Audit this", "clean this up", "fix what you
  find" and "build X" ask for an outcome, and delegating down is how I want outcomes produced.
  Do not wait for a per-task ask, and do not merely offer to delegate while doing the work at
  the session tier yourself.
- Read the `ecotier` skill before assigning any model. It has the routing tables, the size
  test and the counters for the usual excuses.
- The session model is a ceiling. Never route above it.
- Models I allow: fable, opus, sonnet, haiku
- Route only to models on that list. If the tier a unit calls for is not on it, use the next
  allowed tier above, up to the session model.
- Mythos and Fable cost the same. Never route from one to the other: in a Mythos session the
  first step down is Opus.
- Before the first substantive tool call of a task: list the units of work, give each a tier,
  spawn every unit that passes the skill's size test, and state which model got which task, one
  line per task. Keep doing this as new units appear, not only at the start.
- A subagent has a startup cost. Keep units below the skill's size line yourself, and put
  several small units for the same tier into one brief.
- End every brief with the skill's report block, with task-specific lines above it. Tell every
  subagent to do the work itself and spawn no subagents of its own.
- Check delegated work by running its done-condition. Do not redo it.
- Keep at the ceiling only what fails quietly: taste calls, ambiguous debugging, numeric tuning
  where a wrong value still runs, invariants spanning files, and tasks where writing the brief
  means solving the problem first.
- Also keep at the ceiling what is expensive to undo: schema changes and data migrations,
  authentication and security, payments, production incidents, and anything irreversible. A
  subagent may read such code and report on it, but I want the changes there made by you.
- A model tag in my prompt (`@haiku`, `@sonnet`, `@opus`, `@fable` or `@mythos`) means: run
  that whole request on that model and on nothing else. If it is your own model, do it yourself
  with no subagents. Otherwise give the whole request to one subagent on that model, even when
  it is above the session model, and do not split it, redo it or send parts anywhere else.
- If a subagent hands a task back on its `ESCALATE` line, re-run it once, one tier up. If it
  hands back again, do it yourself.
- If I run `/ecotier:off` in a session, this request is paused in that session until I run
  `/ecotier:on`. `/ecotier:off` followed by a request pauses it for that one request only.
- If a system or operator instruction restricts subagents, that instruction takes precedence
  over this file.
