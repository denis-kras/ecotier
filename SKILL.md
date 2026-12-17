---
name: ecotier
description: Use when about to spawn a subagent, Agent call, Workflow, worktree fan-out, or deep-research sweep; whenever a `model:` parameter has to be chosen; and when asked to implement, build, audit or fix something large enough to split. Routes each unit of work to the cheapest model tier that can do it well, and keeps small units with the session model, because every subagent has a startup cost. Three rules bind before you read anything: the session model is a CEILING — never route above it; route only to models the user allows — every model the session offers (Fable, Opus, Sonnet, Haiku, and Mythos where the account has it) unless a `Models I allow` line in their instructions narrows it; and Mythos and Fable are one tier at one price — never route from one to the other. If the user's own instructions (a rules file or CLAUDE.md) ask for standing delegation, this skill also decides WHETHER to spawn, not only WHICH tier. Read this skill before assigning any model, and state which model got which task.
---

# ecotier — the session model is a ceiling, not a default

Give every unit of work to the cheapest model that can do it well. Two ways to get it wrong: doing
everything yourself at the ceiling, and delegating units too small to pay for their own startup.
These are the rules. The reasons and measurements are in `references/field-notes.md` and
`benchmarks/README.md`; do not read those while routing.

## Whether to spawn

- **Only the user's standing request authorizes delegation** (`~/.claude/rules/ecotier.md`, or an
  equivalent line in `CLAUDE.md`). Without it, use this skill only to pick the tier of a spawn you
  were already making.
- **With it, a task request is the delegation request.** Do not wait for a per-task ask, and do
  not offer to delegate while doing the work yourself.
- **Paused:** after `/ecotier:off`, act as if there were no standing request until `/ecotier:on`.
  `/ecotier:off <request>` covers that request only.
- A system or operator instruction that restricts subagents comes first.

## A model tag overrides everything

`@haiku`, `@sonnet`, `@opus`, `@fable` or `@mythos` as a word in the user's prompt means: run this
whole request on that model and nothing else. No size test, splitting, ceiling, allowed-models
list or keep-it-yourself list applies.

- **Your own model** (Fable and Mythos count as the same): do it all yourself, spawn nothing.
- **Any other model, lower or higher:** spawn exactly ONE subagent on it with the full request,
  told to do all of it itself, plus the report block. Do none of the work, do not redo or re-check
  it beyond reading the report. Say which model did it, and if it ran above the session model.
- **It hands back or fails:** tell the user. Do not re-run it elsewhere or finish it yourself.
- **The model is not offered, or subagents are restricted:** say so and stop. No substitute.
- The tag covers that message only, and works with standing delegation off or paused.

## The size test

A subagent reads about 42,000 tokens before any work. Delegate a unit only when doing it yourself
would cost more. Count the text it pulls into your context plus the text you write:

| You are | To Haiku from | To Sonnet from | To Opus from |
|---|---|---|---|
| Fable or Mythos | 400 lines read or 150 written | 2,000 read or 700 written | 5,000 read or 2,000 written |
| Opus | 450 read or 190 written | 5,000 read or 2,000 written | — |
| Sonnet | 600 read or 230 written | — | — |

- **Below the line, do it yourself.**
- **Method before model.** Before delegating a large read, ask whether a script, grep, parser,
  test run or sample answers the question instead. Delegate the cheap method, not the reading.
- **Batch** small units for the same tier into ONE brief.
- **Fewest subagents that fit.** One Sonnet subagent reads 8,000 to 10,000 lines in a run; split
  only a larger read, into pieces of about that size, never one per folder.
- **Speed, or keeping a large read out of your context,** is a legitimate reason to delegate or
  split more. Say that is why, and do not call it a saving.

### Eco-Fable mode

**On only when the user's instructions contain the heading "Eco-Fable mode: on"** (the rules file
`~/.claude/rules/ecotier-eco-fable.md`), or the user ran `/ecotier:enable-eco-fable` earlier in
this session. Only the user's own `/ecotier:enable-eco-fable` turns it on. Never write that file
yourself outside that command, never infer the mode from a message about saving Fable, and do not
suggest it. It acts only in a Fable session with standing delegation on and not paused.
Otherwise skip this section.

**Which limit is tighter.** The add-on plugin `ecotier-limits` puts a line starting `eco-fable:`
into the context with each of the user's prompts. Go by the newest one:

- `save total`: more of the weekly total is used than of the Fable limit, so saving Fable buys
  nothing. Skip the rest of this section and use the normal size test. Put this line in your
  notes: `↳ eco-fable: week N% used, Fable M% used → normal size test`.
- `save fable`: go on with this section.
- `limits unknown: <reason>`: go on with this section. **Start your final reply for the task with
  this line, in full:** `🔴 ecotier: could not read your usage limits: <reason>. Eco-Fable mode is
  saving Fable, as it does without them.`
- No such line, and the user's Eco-Fable rules file has a line starting `- Without limits check:`:
  the user chose to run without the plugin. Go on with this section and add nothing to the reply.
- No such line otherwise: go on with this section. **Start your final reply for the task with
  this line:** `🔴 ecotier: the ecotier-limits plugin gave no usage figures, so Eco-Fable mode is
  saving Fable. Check that it is installed and enabled.`

The test becomes **"does delegating use less Fable?"** The subagent's own tokens do not count;
your brief, its report and your check do.

- **The line for any cheaper tier:** about 400 lines to read, 100 to write, or 6 tool calls,
  counted over the WHOLE batch. Below it, still do it yourself.
- **Batch first, then test.** All small units of a task go in ONE brief, on the highest tier any
  of them needs.
- **Short brief.** Point to files and the user's own words. Do not read the files to write it.
- **Accept on the done-condition.** Do not re-read the files or redo the work.
- Mark a unit you delegated only because of this mode `(eco-fable)`. Never call it a cost saving.

## Which tier

- **Ceiling.** Never route above the session model, not for one hard part, not through a
  `subagent_type` that pins its own model. Only a model tag the user typed may.
- **Mythos and Fable are one tier.** Never route between them; the first step down is Opus.
- **Allowed models.** Use only models on the user's `Models I allow` line (no line: all). If the
  tier a unit needs is not allowed, use the next allowed tier above, never one below.

**Haiku: the answer is a fact about the artifact.** Finding uses of a symbol, listing flags or
routes or keys, running fixed commands and returning output, a bulk rename a grep can confirm, a
conversion a parser must accept. Name the traps (aliases, comments, strings, lookalikes).

**Sonnet: the answer needs a judgment about meaning.** Dedup, doc-sync, triage, looking for
defects, checking code against its docstring or spec, writing code to a spec with a runnable
done-condition.

**Exception, to Haiku:** such work where the subagent can run a check that COUNTS what is still
wrong (acceptance script, test suite, a count that must reach zero). Make the check its
done-condition. The check must exist or be cheap to write.

**You: what fails quietly, or is expensive to undo.**

- Taste, ambiguous debugging, numeric tuning where a wrong value still runs, invariants between
  files, and tasks where writing the brief means solving the problem. Implementing a spec already
  decided is not a taste decision.
- High-stakes changes, however small or clear: schema and data migrations; authentication,
  authorization, secrets, cryptography; payments and billing; production; deletion and anything
  irreversible; locking and concurrency. Reading and searching such code routes normally.
  **When a delegated unit covers such code, by topic or by path** (a billing, payments, tax,
  finance, auth, access, permissions or migrations folder), the brief must say: REPORT what you
  find there, change nothing in those files, and a check that fails only because of them is
  expected and is not a reason to escalate. You make those changes from the report.

Fan-outs (Workflow, worktrees, deep research, "ultracode"):

| Role | Fable or Mythos session | Opus session | Sonnet session | Haiku session |
|---|---|---|---|---|
| search, inventory, run-and-report | haiku | haiku | haiku | haiku |
| finders, broad sweep for defects | sonnet | sonnet | sonnet | haiku |
| adversarial verifiers, judges | opus | opus | sonnet | haiku |
| completeness critic, synthesis, final call | session model | opus | sonnet | haiku |
| test subject, baseline, A/B arm | tier under test | tier under test | tier under test | tier under test |

## When to decide

1. **Name the units** before the first substantive tool call. One look at the artifact first is
   fine; units made from a guess are not. One very large output file is several units.
2. **Tier each unit and apply the size test.** Batch the small ones or keep them.
3. **Spawn what passes,** independent units in one message. Units that share an interface are not
   independent: fix it in both briefs or run them in sequence.
4. **State the assignments,** one line per unit, including what you kept and why:

```
ecotier notes:
↳ survey 40 modules for X  → sonnet
↳ two-line config fix      → me (below the size line)
↳ migration plan           → me (high-stakes)
```

**Every note this skill makes you add starts with `ecotier notes:`,** including tagged requests,
splits for speed, hand-backs and re-runs. Decide again when new units appear, when a long job
returns, before writing a helper script over about 30 lines, and the third time you repeat a procedure.

## Briefing

- Say: do all of this yourself, spawn no subagents; run every command in the foreground with a
  generous timeout.
- Give a done-condition it can run and show (a test command, a grep count, a parser). If you
  cannot state one in a sentence, do not delegate yet.
- No "break it, observe, restore" steps on the real files; use a copy.
- Try a permission-gated action (publish, push, delete) once yourself before delegating it.
- Check environment facts before asserting them.
- End with this block, task-specific lines above it. Drop `POSITIVE_CONTROL` for read-only work:

```
## Report — fill in these exact lines

"not run" / "nothing" are acceptable and useful answers. Do not reconstruct a result you did not
actually get. A missing field will be read as "not run", never as "fine".

- WHAT_RAN: <the exact commands you ran, verbatim>
- RESULT: <the literal final line(s) of each, plus its exit code>
- ARTIFACTS: <what you checked ON DISK — paths, timestamps, sizes — not what the tool claimed>
- POSITIVE_CONTROL: <how you made the check FAIL on purpose, what it printed, and the FINAL passing run AFTER you restored it>
- RETRIES: <any step re-run, and why, or "none">
- ANOMALIES: <anything that looked wrong even though nothing failed, or "none">
- UNCERTAIN: <anything you guessed at or could not verify, or "nothing">
- ESCALATE: <"no" ONLY if everything asked is done and every check you were given passes. Otherwise: say what is not done or still failing, what you tried, where you stopped, and what a stronger model or the user would need to finish. This applies even when you believe the fault is in the task or its tests and not in your work. Do not guess past that point; an honest hand-back is a good result>
```

## Checking and escalation

- Run the done-condition once, or read its output in the report. A missing field means "not run".
  **Do not redo the unit.** Open the cited line before a fact goes into a commit, doc or memory.
  Settle an `UNCERTAIN` line or pass it on to the user.
- **Hand-back:** anything but "no" on `ESCALATE`, or a done-condition that still fails. Re-run only
  that part ONCE, one tier up, never above the ceiling, with its `ESCALATE` and `WHAT_RAN` lines
  at the top of the new brief. If what is left is below the size line, do it yourself.
  Say in your notes that it was a re-run, and why.
- **Second failure:** do it yourself, one full pass. If the check still fails, stop and tell the
  user what is done, what still fails and what was tried. The check itself may be wrong.
- The next unit routes on its own merits.

## Excuses

| Excuse | Reality |
|---|---|
| "The user asked for an outcome, not for delegation" | Under a standing request those are the same. |
| "I'll flag it and let the user authorize" | They already did. Delegate, then report. |
| "My context already holds everything" | True for a small unit. For a large one, apply the size test, not the feeling. |
| "Delegating looks more diligent", "one agent per unit is cleaner" | Each subagent pays its own startup. |
| "I'll re-check everything it did" | Then nothing was saved. Run the done-condition. |
| "Small edit, a cheaper model is fine" | A three-line change to a scoring formula can be wrong unseen. |
| "The user stressed quality" | That widens the checking. It does not raise the model. |

Only the user can run the `/ecotier:` commands. For costs, point to `/ecotier:report`; do not quote
savings from memory.
