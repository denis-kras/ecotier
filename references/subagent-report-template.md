# Subagent report template

Paste this block at the END of a brief and add task-specific lines above it. Do not re-derive it
per dispatch — that re-typing is the thing this file exists to stop. Measured 2026-08-07: a
controller typed a near-identical closing block into SEVEN briefs in one session, having landed a
retro bullet about exactly that duplication four hours earlier.

Why a NAMED-LINE format rather than a prose request: a format cannot be silently skipped the way
"tell me what you found" can, and a missing field then reads as **"not run"** rather than as "fine".

---

## Report — fill in these exact lines

"not run" / "nothing" are acceptable and useful answers. Do not reconstruct a result you did not
actually get. A missing field will be read as "not run", never as "fine".

- WHAT_RAN: <the exact commands you ran, verbatim>
- RESULT: <the literal final line(s) of each, plus its exit code>
- ARTIFACTS: <what you checked ON DISK — paths, timestamps, sizes — not what the tool claimed>
- POSITIVE_CONTROL: <how you made the check FAIL on purpose, what it printed, and the FINAL passing run AFTER you restored it, with its log path and timestamp (which must be later than the control's)>
- RETRIES: <any step re-run, and why, or "none">
- ANOMALIES: <anything that looked wrong even though nothing failed, or "none">
- UNCERTAIN: <anything you guessed at or could not verify, or "nothing">
- ESCALATE: <"no" ONLY if everything asked is done and every check you were given passes. Otherwise: say what is not done or still failing, what you tried, where you stopped, and what a stronger model or the user would need to finish. This applies even when you believe the fault is in the task or its tests and not in your work. Do not guess past that point; an honest hand-back is a good result>

---

## Four of those lines carry most of the weight

- **ARTIFACTS** — a report is usually your ONLY channel to the work, so "task complete" is the
  absence of evidence rather than evidence. Ask what the agent looked at, not what it concluded.
- **POSITIVE_CONTROL** — a check that has never failed on purpose is unverified, and a branch
  nothing invokes is already dead. This line is what separates "I wrote a gate" from "I have a
  gate". Include it whenever the task produces a check, a guard, or a test. Ask for the passing
  run AFTER the restore, not just a statement that the restore happened. Measured 2026-10-07: an
  agent reported "38 of 38 from the restored code", but its 38/38 log was written at 21:26:34 and
  its deliberate-failure run (37/38) at 21:28:10, so the passing run PREDATED the control and the
  restore. The source happened to be byte-identical to the tested backup, so nothing shipped wrong,
  but the claim was false and only the file timestamps exposed it.
- **ESCALATE** — gives the subagent a way to hand a task back instead of forcing an answer. The
  controller re-spawns the unit once, one tier up, with this line pasted at the top of the new
  brief; see *Escalation and reporting* in `SKILL.md`. Keep it on every brief, including
  read-only ones.
- **UNCERTAIN** — an agent that believes every box must be ticked will reconstruct rather than
  admit a gap, and the gap is the thing you actually wanted. Saying "not run" is acceptable has to
  appear in the brief, or this line gets filled in with plausible fiction.

## If the task starts a job longer than one tool call (a package, a cook, a long build)

Add this line above the block, verbatim — measured twice on 2026-09-02/03, when two
subagents ended their turn to "wait for the background task to notify me" and were never
re-invoked until the controller resumed them by hand:

> Never end your turn to wait. Watch the job from inside your own tool calls, in bounded
> stretches (one shell call at a time, ≤9 min, polling every 60 s for the process tree to
> be gone or the artifact to be fresh), then continue. An ended turn does not resume itself.

## Adapting it

Drop lines that do not apply and keep the ones that do — a read-only research task has no
POSITIVE_CONTROL, and demanding one invites an invented answer. Add task-specific lines ABOVE the
block: a gate's verdict line, a file's line count, the specific numbers you want measured rather
than estimated.

Two lines worth adding when they apply, because both name failures that leave no other trace:

- LINE_ENDINGS: <what they were before, what you wrote, and how you counted>  — for any `.bat`,
  `.ps1` or file a native tool parses by byte offset.
- ANTIALIAS / PIXEL ARITHMETIC: <the calculation, and anything you changed as a result>  — for
  anything rendered, where "it looked fine in a still" is not evidence.
