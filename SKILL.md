---
name: ecotier
description: Use when about to spawn a subagent, Agent call, Workflow, worktree fan-out, or deep-research sweep; whenever a `model:` parameter has to be chosen; and when asked to implement, build, audit or fix something large enough to split. Routes each unit of work to the cheapest model tier that can do it well, and keeps small units with the session model, because every subagent has a startup cost. Three rules bind before you read anything: the session model is a CEILING — never route above it; route only to models the user allows — every model the session offers (Fable, Opus, Sonnet, Haiku, and Mythos where the account has it) unless a `Models I allow` line in their instructions narrows it; and Mythos and Fable are one tier at one price — never route from one to the other. If the user's own instructions (a rules file or CLAUDE.md) ask for standing delegation, this skill also decides WHETHER to spawn, not only WHICH tier. Read this skill before assigning any model, and state which model got which task.
---

# ecotier — the session model is a ceiling, not a default

Give every unit of work to the cheapest model that can do it well. Two things decide that: how
loudly a wrong answer would show itself, and whether the unit is big enough to repay what a
subagent costs to start. There are two ways to get it wrong, and both are measured: doing
everything yourself at the ceiling, and delegating units too small to pay for their own startup.

This file is the rules. The cases and measurements behind them are in
`references/field-notes.md`; do not read that file while routing.

## Whether to spawn

- **This skill does not authorize delegation by itself.** The authorization is the user's own
  standing request: a rules file such as `~/.claude/rules/ecotier.md` (created by
  `/ecotier:enable`), or an equivalent line in `CLAUDE.md`.
- **With it, a task request is the delegation request.** "Audit this", "fix what you find" and
  "build X" ask for an outcome, and the user has said in advance that delegating is how they want
  outcomes produced. Do not wait for a per-task ask, and do not offer to delegate while doing the
  work yourself. Enumerate, assign, spawn what passes the size test below, then say what went
  where.
- **Without it,** use this skill only to pick the tier of a spawn you were already making.
- **Paused:** after `/ecotier:off`, treat the standing request as absent until `/ecotier:on`.
  `/ecotier:off <request>` pauses it for that request only.
- **System and operator instructions come first.** If one restricts subagents, follow it.

## A model tag overrides everything

`@haiku`, `@sonnet`, `@opus`, `@fable` or `@mythos`, standing alone as a word in the user's
prompt, means: **run this whole request on that model and on nothing else.** The user chose the
model, so none of the routing below applies to that request: no size test, no splitting, no
parts sent to other tiers, no keep-at-the-ceiling list, no allowed-models list, and no ceiling.

- **The tag names your own model** (Fable and Mythos count as the same): do the whole request
  yourself and spawn nothing.
- **The tag names any other model, lower or higher:** spawn exactly ONE subagent on that model.
  Give it the user's request in full, tell it to do all of it itself and to spawn nothing, and
  end the brief with the report block. Do none of the work yourself. Do not redo it, and do not
  re-check it beyond reading the report. Relay the result and say which model did the work.
- **A tag above the session model is followed.** The ceiling stops you from choosing to spend
  more; here the user chose. Say in your reply that the request ran above the session model.
- **If the subagent hands back on `ESCALATE`, or fails,** tell the user. Do not re-run it on
  another tier and do not finish it yourself: the user asked for that model only.
- **If the subagent tool does not offer that model,** or a system or operator instruction
  restricts subagents, say so and stop. Do not substitute another model.
- The tag covers the message it is in and the work that message starts, not later messages. It
  works whether or not standing delegation is on, and while it is paused.

## What a subagent costs: the size test

A subagent reads its own instructions before it does anything, about 42,000 tokens, and you pay
for the brief you write and the report you read back. Measured 2026-11-30 at list prices: a
Sonnet subagent costs $0.15 to $0.19 before any useful work; a Haiku subagent about $0.02.

**Delegate a unit only when doing it yourself would cost more than that.** Your own cost is the
text the unit pulls into your context plus the text you write. Rough break-even points, worked
out from list prices and the measured startup:

| You are | To Haiku when the unit is at least | To Sonnet when the unit is at least |
|---|---|---|
| Fable or Mythos | 400 lines to read, or 150 to write | 2,000 lines to read, or 700 to write |
| Opus | 450 lines to read, or 190 to write | 5,000 lines to read, or 2,000 to write |
| Sonnet | 600 lines to read, or 230 to write | — |

Fable or Mythos to Opus pays only at about 5,000 lines to read or 2,000 to write.

- **Below the line, do it yourself.** A unit you can finish in a few tool calls is cheaper
  inline at any tier. Do not spawn it to look thorough.
- **Batch.** Several small units for the same tier go in ONE brief, so they share one startup.
  Split only when units are large or must not see each other's work.
- **Use the fewest subagents that fit.** Every extra subagent is another startup. One Sonnet
  subagent can read 8,000 to 10,000 lines in a single run; do not cut a read into smaller
  pieces than that. Split a larger read into pieces of about that size, not into one piece per
  folder. Splitting further buys speed, not savings: if speed is why, say so.
- **Count what you would have to READ.** Delegation pays best on work that would drag a lot of
  text into your context: surveying many files, long logs, wide searches whose output you do not
  need verbatim. It pays worst on short edits you have already located.
- **Time is a separate reason.** Independent units in parallel finish sooner, and a subagent
  keeps a large read out of your context. Both are legitimate. Say that is why, and do not count
  it as a saving.

Measured 2026-11-30, every run fully correct with and without delegation (42 of 42):

- **Small units, all delegated (first version of this skill): 32% dearer.** Four small jobs went
  to four subagents, and the session model then re-did the checking.
- **Small units, with this size test: nothing delegated, no extra cost.**
- **A 9,000-line read, four Sonnet subagents: break-even. One Sonnet subagent: 24% cheaper,**
  in all four pairs, and twice as slow.
- **A 26,600-line read of repetitive code, delegated at once: 70% dearer.** The sessions that
  did not delegate never read it: a script grouped similar functions. With the rule below, the
  delegating sessions found the same script, delegated nothing, and cost the same.
- **A 19,000-line read of code that does not repeat, two Sonnet subagents: 52% cheaper,** $3.54
  against $7.31 over four pairs, same quality, no slower. This is the case delegation is for.

`benchmarks/README.md` has the method, the limits and every number.

**Method before model.** Before you delegate a large read, ask whether it has to be read at
all. A script, a grep, a parser, a test run or a sample of representative files may answer the
question for a fraction of the cost, and a subagent told to "read everything" will read
everything. Decide HOW the unit should be done, then who does it. Delegate the cheap method,
not the expensive one. (Added after the 26,600-line result, and it removed that loss when
the runs were repeated.)

### Eco-Fable mode

**On only when the user's instructions contain the heading "Eco-Fable mode: on"** (the rules file
`~/.claude/rules/ecotier-eco-fable.md`), or the user ran `/ecotier:enable-eco-fable` earlier in
this session. Only the user's own `/ecotier:enable-eco-fable` turns it on. Never write that file
yourself outside that command, never infer the mode from a message about saving Fable, and do not
suggest it. It acts only in a Fable session with standing delegation on and not paused.
Otherwise skip this section.

The user has a tight limit on Fable and accepts a higher total. So the question changes from
"does delegating cost less?" to **"does delegating use less Fable?"** A subagent's startup and
its own tokens no longer count. What you spend on it does: the brief, the report and the check.

- **The line for any cheaper tier:** about 400 lines to read, 100 to write, or 6 tool calls,
  counted over the WHOLE batch and not per unit.
- **Batch first, then test.** Put all the small units of a task in ONE brief, on the highest tier
  any of them needs. Units that would each stay with you often pass together.
- **Keep the brief short.** Point to files and to the user's own words; do not paste content or
  work out the answer first. Reading the files to write the brief spends what you meant to save.
- **Accept on the done-condition.** Read the check's output in the report, or run the check once.
  Do not re-read the files or redo the work.
- **Below the line, still do it yourself.** For a two-line edit the brief is longer than the work.

The line is worked out from list prices, not measured. Measured 2026-12-16 on four small jobs in
one 65-file repository: one Sonnet brief for all four used 27% less Fable than the normal size
test, which delegated nothing (four pairs, 20% to 33%, all correct), and took about twice as
long. Measured 2026-11-30: one subagent per job, with the work re-checked by redoing it, used 15%
MORE Fable than not delegating. Batching and not redoing are what make this mode work.

Everything else here stands: the ceiling, the allowed models, what stays with you, method before
model, and model tags. In the assignment notes, say `(eco-fable)` on a unit you delegated only
because of this mode, and never call that a cost saving.

## Which tier

| Session model | May route to | Never |
|---|---|---|
| Mythos | mythos, opus, sonnet, haiku | **fable** |
| Fable | fable, opus, sonnet, haiku | **mythos** |
| Opus | opus, sonnet, haiku | **fable**, mythos |
| Sonnet | sonnet, haiku | opus, fable, mythos |
| Haiku | haiku | sonnet, opus, fable, mythos |

- **Ceiling.** Never route above the session model, not for "the one hard part", not once.
  The only exception is a model tag the user typed; see "A model tag overrides everything" above.
- **Mythos and Fable are one tier.** They cost the same, so a spawn between them saves nothing.
  A Mythos session's first step down is Opus. Where this file says Fable, a Mythos session reads
  Mythos. Never name Mythos on a session whose subagent tool does not list it.
- **Allowed models.** Route only to models on the user's `Models I allow` line. With no such
  line, every model the session offers is allowed. If the tier a unit calls for is not allowed,
  use the next allowed tier above, up to the session model, never one below.
- A `subagent_type` that pins its own model still obeys the ceiling.

**Haiku: the answer is a fact about the artifact.** Finding where a symbol is used, listing
every flag or route or key, running a fixed list of commands and returning the output, a bulk
rename a grep can confirm, a format conversion a parser must accept. Name the traps in the brief
(aliases, comments, strings, lookalikes). Measured 2026-11-30: Haiku matched Sonnet on search,
inventory and run-and-report (9 of 9 exact each) and cost about a twelfth as much.

**Sonnet: the answer needs a judgment about meaning,** and the unit is big enough: dedup,
doc-sync, triage, looking for defects, checking code against its docstring or spec, writing
code to a spec with a runnable done-condition. Haiku missed one pair in three dedup runs; these
do not go to Haiku.

Haiku is close on this work, and that is the reason not to trust it by default. Measured
2026-11-30 on audits of 160 unique modules (find and fix every function that contradicts its
docstring, 40 per run): Haiku was fully correct in 6 of 14 runs and missed 12 of 560 functions.
It made no difference who wrote the brief or how the work was cut: 2 of 4 when a session
following this skill routed the read to it, 3 of 6 briefed directly as one subagent, 1 of 4
briefed directly as two subagents with half each. The same few functions were missed again and
again. Sonnet was fully correct in 5 of 6 runs (4 of 4 routed) and missed 2 of 240. Haiku
routing cost 67% less than not delegating, Sonnet routing 52% less. A miss in a read like this
is quiet, so the default stays Sonnet. A user who wants the cheaper read can ask for it with
`@haiku`.

**Exception: a runnable check that counts what remains.** If the subagent can run a check that
shows how much is still wrong (an acceptance script, a test suite, a count that must reach
zero), a miss is no longer quiet. Send this work to Haiku, give it the check as its
done-condition, and re-run whatever it hands back one tier up. Measured 2026-12-02 and
2026-12-03 on the same audit with such a check: Haiku-routed sessions were fully correct in 22
of 22 (three of them through a re-run on Sonnet), Sonnet-routed in 14 of 14. On ten
repositories run both ways Haiku routing cost 31% less ($1.63 against $2.35) and needed no
re-run; in 15 repositories not picked for it, none did. Where a re-run was needed (one
repository, picked because Haiku fails on it) the session cost about $3.50, more than Sonnet
routing. The check has to exist already or be cheap to write;
without one, the default above stands.

**You: what fails quietly, and what is expensive to undo.**

- Taste decisions, ambiguous debugging (symptom known, cause not), numeric tuning where a wrong
  value still runs, invariants that live between files, and any task where writing the brief
  means solving the problem first. Implementing a spec you have already decided is not a taste
  decision.
- High-stakes changes, however clear the brief: schema changes and data migrations;
  authentication, authorization, secrets and cryptography; payments and billing logic;
  production incidents and anything run against production; deleting data or anything that
  cannot be undone; locking and concurrency. Reading and searching around such code routes
  normally. The change and the decision stay with you.
  **Apply this when you write the brief, by topic and by path.** If a delegated unit covers code
  of this kind (a billing, payments, tax, finance, auth, access, permissions or migrations
  folder or module, or anything else on the list), tell the subagent in the brief to REPORT what
  it finds there and to change nothing in those files. You make those changes yourself from its
  report. Say too that a check which still fails only because of those untouched files is
  expected and is not a reason to write anything but "no" on `ESCALATE`; otherwise the subagent
  hands back a unit it finished. Measured 2026-11-30: without this sentence, a session let a subagent make 9 fixes in
  billing, tax, finance and access modules as part of a larger audit.

For multi-agent fan-outs (Workflow, worktrees, deep research, "ultracode"):

| Role | Fable or Mythos session | Opus session | Sonnet session | Haiku session |
|---|---|---|---|---|
| search, inventory, run-and-report | haiku | haiku | haiku | haiku |
| finders, broad sweep for defects | sonnet | sonnet | sonnet | haiku |
| adversarial verifiers, judges, refuters | opus | opus | sonnet | haiku |
| completeness critic, synthesis, final call | session model | opus | sonnet | haiku |
| test subject, baseline, A/B arm | tier under test | tier under test | tier under test | tier under test |

Never demote the critic to save money: it is one agent over prose, and demoting it voids the
run quietly.

## When to decide

Every unit gets a tier when it appears, not only at the start of a task.

1. **Name the units** before the first substantive tool call. A deliverable that is one very
   large file is several units: subagent output is capped.
2. **If you have not looked at the artifact yet, take one look first.** Units written from a
   theory about something nobody has opened are hypotheses, and one measurement retires most of
   them. Ask: can I state the done-condition from the artifact, or only from my guess?
3. **Give each unit a tier and apply the size test.** Batch the small ones or keep them.
4. **Spawn what passes,** independent units in one message. Two units that touch a shared
   interface, or one that edits a script another runs, are not independent: fix the interface
   in both briefs, or sequence them.
5. **State the assignments,** one line per unit, including what you kept and why, under the
   heading `ecotier notes:`:

```
ecotier notes:
↳ survey 40 modules for X  → sonnet
↳ flag inventory + rename  → haiku (one brief)
↳ two-line config fix      → me (below the size line)
↳ migration plan           → me (high-stakes)
```

**Every note this skill makes you add to a reply starts with `ecotier notes:`.** That covers
the assignment lines above, saying which model did a tagged request or that it ran above the
session model, saying that a split was for speed, and reporting a hand-back or a re-run one
tier up. The user must be able to tell at a glance which lines come from this skill and which
are the answer to their request. One heading per group of lines is enough; a single note goes
on the same line, as in `ecotier notes: re-ran the parser unit on opus after sonnet handed back`.

Do it again whenever a long job returns, before writing any script over about 30 lines that is
not the thing you are debugging, and the third time you run the same procedure. Spawn during a
blocked wait, not instead of it.

## Briefing

- **Say in every brief: do all of this yourself, spawn no subagents.** A subagent that is not
  told this may hand the work on again. Measured 2026-11-30: a Haiku subagent given a
  160-module read re-delegated it to 6 subagents of its own, and the result missed a function.
- **End every brief with this block,** with task-specific lines above it. It is also in
  `references/subagent-report-template.md` with notes on each line; you do not need to open that
  file to paste it.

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

  Drop `POSITIVE_CONTROL` for read-only work. Keep the rest.
- **Give the done-condition** the subagent must run and show: the test command, the count a grep
  must return, the parser that must accept the file. Passing `model:` before you can state the
  done-condition in one sentence is a red flag.
- **Have the subagent prove its own result.** Ask for the check's output in the report, so you
  can accept the unit without repeating it.
- **Foreground only.** Say that every command runs in the foreground with a generous timeout. A
  subagent that backgrounds a step and ends its turn does not come back.
- **No temporarily destructive steps.** "Break X, observe, restore" has no crash-safe moment.
  Prove a failure path on a copy.
- **Probe a permission-gated action once yourself** (publishing, pushing, deleting, exporting)
  before delegating it. A subagent cannot escalate a denial and burns its run finding out.
- **Check environment facts before asserting them** in a brief (line endings, paths, timeouts).
- **A message to a running subagent** offers figures as corroboration, never "take these as
  read", and never changes the return format mid-task.

## Checking what comes back

A report is an artifact, not a result. Check it, cheaply:

- **Run the done-condition, or read its output in the report.** One test run, one count, one
  parse, `git status`. A missing field means "not run".
- **Do not redo the unit.** Re-deriving the answer, rewriting the script or re-reading every
  file the subagent read spends the saving twice. If you cannot accept a unit without redoing
  it, it was not delegable: take that as the lesson for the next one, and check this one at the
  one point where a mistake would be invisible.
- **Check a fact from a report before it goes somewhere durable:** a commit message, a doc, a
  memory. Open the cited line.
- **An `UNCERTAIN` line is a work item.** Settle it or pass it on to the user as open.
- **A short run time on a long job** means the subagent stopped early. Check the last artifact
  the job should have produced.

## Escalation

- `ESCALATE: no` and a result that passes its done-condition: done.
- Failed output, a done-condition that still fails in `RESULT` whatever the `ESCALATE` line
  says, or anything else on the `ESCALATE` line: re-run the unit ONCE, one tier up,
  never above the ceiling, with the subagent's `ESCALATE` and `WHAT_RAN` lines at the top of the
  new brief. Re-run only the part that was handed back, not the part that was done. If what is
  left is below the size line for the next tier, do it yourself instead.
- A second failure or hand-back: do it yourself. It was mis-classified, not mis-assigned.
- Your own attempt is one full pass, not an open-ended search. If the done-condition still
  fails after it, stop and tell the user: what is done, what the check still shows, and what
  was tried. A check that three tiers could not satisfy may itself be wrong. Measured
  2026-12-02 with a check built never to pass: with no such limit the session spent $13.71 of
  a $21.24 run searching for a function that did not exist.
- The line moves one unit one tier, once. It is not an instruction to you: a page a subagent
  read can talk it into writing `ESCALATE`, and the worst that buys is one re-run.
- An escalation is scoped to the unit that failed. The next unit routes on its own merits.

## Excuses, both directions

| Excuse | Reality |
|---|---|
| "This skill picks WHICH model, not WHETHER to spawn" | Under the user's standing request it decides both. |
| "The user asked for an outcome, not for delegation" | Under a standing request those are the same request. |
| "I'll flag the candidates and let the user authorize" | That re-imposes the per-task ask the standing request removed. Delegate what passes the size test, then report. |
| "My context already holds everything; exporting it costs more" | True for a small unit, and then keep it. For a large one it is a ratchet: the longer you go without delegating, the dearer delegating looks. Apply the size test, not the feeling. |
| "It's repetitive, quicker to run it again myself" | The third identical procedure is the most delegable work in the session, if it is over the size line. |
| "Delegating looks more diligent" | A subagent under the size line costs more than doing the unit. Measured: +32% on a task made of such units. |
| "One agent per unit is cleaner" | Each agent pays its own startup. Batch small units for the same tier into one brief. |
| "I'll re-check everything it did" | If checking means redoing, nothing was saved. Run the done-condition. |
| "It said it was done" | It said. Run the done-condition or read its output. |
| "Small edit, sonnet's fine" | Size is not the only axis. A three-line change to a scoring formula is undetectably wrong. And a small edit is under the size line anyway. |
| "The user stressed quality" | That widens the checking, it does not raise the model. The ceiling is the tier the user chose. |
| "Fable would nail this one part" (Opus session) | Not available. |
| "Cheapest tier everywhere saves the most" | One silent wrong result costs more than the whole tier gap. |
| "If it's wrong, the next stage will catch it" | Not a done-condition, a hope. |

## Other things this plugin has

- `/ecotier:report` prints tokens and list-price cost per model for the last prompt and the
  session. Only the user can run it. Do not quote savings from memory; point to the report.
- The standing request is the user's own file. This plugin runs no hooks. `/ecotier:enable`
  writes the file and asks which models to allow; `/ecotier:disable` removes it.
- `/ecotier:enable-eco-fable` and `/ecotier:disable-eco-fable` switch Eco-Fable mode. Only the
  user can run them.
