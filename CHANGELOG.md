# Changelog

Every change to EcoTier gets a new version and an entry here, newest first. The version is set
in `.claude-plugin/plugin.json`, and Claude Code installs an update only when that version
changes.

Until 1.0.0, the middle number goes up when a rule, a command or the standing request changes
what Claude does, and the last number goes up for wording, documentation, tests and fixes that
do not.

## 0.4.1 (2026-12-18)

- No rule changed. `benchmarks/README.md` has a new section on effort levels: on the 160-module
  audit with no check, Haiku at `xhigh` and Sonnet at its default came out about level in misses
  and cost, and Sonnet took a fifth of the time. The README says so in one sentence.
- Wording: the README now says the two failed Haiku runs "missed 1 and 2 of their 40 wrong
  functions", and the benchmark notes say "one or two subagents" for the 80-module audit, where
  one of the four runs used two.

## 0.4.0 (2026-12-17)

- Eco-Fable mode now saves Fable only while Fable is the tighter limit. When more of the weekly
  total is used than of the Fable limit, saving Fable buys nothing, so the skill uses the normal
  size test for that task.
- The figures come from a new add-on plugin, `ecotier-limits`, in the same marketplace. It is one
  hook and one shell script. `/ecotier:enable-eco-fable` asks whether to install it, and
  `/ecotier:disable-eco-fable` and `/ecotier:disable` uninstall it. EcoTier itself still has no
  hooks.
- When the figures cannot be read, the mode saves Fable as before and the reply starts with a
  line beginning 🔴 that says what went wrong. The README lists the messages.
- Measured on 2026-12-17 on one task of four small jobs, one session each, all correct: with
  Fable further along the session delegated to one Sonnet subagent, with the week further along
  it delegated nothing, and with no figures it delegated and showed the red line.

## 0.3.1 (2026-12-17)

- `SKILL.md`: after a re-run one tier up, the notes say that it was a re-run and why. The shorter
  text of 0.3.0 no longer said so in that place, and one session named the model without it.
- The pause and hand-back rules were run in live sessions with the short skill, and held:
  `/ecotier:off` in both of its forms, one hand-back, and two in a row. The hand-backs were staged.
  Numbers in `benchmarks/results-live-rules-2026-12-17.json`.
- The standing request did not change, so there is no need to run `/ecotier:enable` again.

## 0.3.0 (2026-12-17)

- `SKILL.md` is about 40% shorter in tokens (roughly 11,000 to 6,600), so each session that loads
  it spends less of the session model. The rules are meant to be unchanged. The removed reasons
  and measurements are at the end of `references/field-notes.md`.
- Checked against the longer version: 16 of 16 routing decisions right in all five runs, on Fable
  and Opus (12 of 16 in one run without the skill), and all eight real tasks fully correct.
  Numbers in `benchmarks/results-short-skill-2026-12-17.json`.
- The standing request did not change, so there is no need to run `/ecotier:enable` again.

## 0.2.0 (2026-12-17)

- New: Eco-Fable mode, for plans that limit Fable more tightly than the other models. In a Fable
  session with standing delegation on, small units are delegated too, in one brief, whenever that
  uses less Fable, even if the total is higher. It is off by default, and only
  `/ecotier:enable-eco-fable` turns it on. `/ecotier:disable-eco-fable` turns it off.
- `/ecotier:disable` also removes the Eco-Fable rules file, if there is one.
- Benchmark: on four small jobs the mode used 27% less Fable (four pairs, every run correct) and
  took about twice as long. Numbers in `benchmarks/results-eco-fable-2026-12-16.json`.
- The standing request did not change, so there is no need to run `/ecotier:enable` again.

## 0.1.1 (2026-12-05)

- README: the install instructions recommend turning on auto-update for the marketplace, because
  Claude Code leaves it off for third-party marketplaces, and the Updates section says how to be
  told about new versions through GitHub releases.

## 0.1.0 (2026-12-05)

First release.

- The skill routes each unit of work to the cheapest model tier that can do it well. The session
  model is a ceiling, only models on the user's `Models I allow` line are used, and Mythos and
  Fable count as one tier.
- A size test: a unit goes to a subagent only when doing it inline would cost more than the
  subagent does, and small units for the same tier share one brief. Before a large read is
  delegated, the session looks for a cheaper method, such as a script.
- Work that fails quietly or is expensive to undo stays with the session model.
- Checking code against its docstring or spec goes to Haiku when the subagent can run a check
  that counts what is still wrong, and to Sonnet otherwise.
- A hand-back is re-run once, one tier up. After a second one the session model makes one full
  pass itself and, if the check still fails, stops and tells the user.
- A model tag (`@haiku`, `@sonnet`, `@opus`, `@fable` or `@mythos`) runs a whole request on that
  model.
- Every note the skill adds to a reply starts with `ecotier notes:`.
- Commands: `/ecotier:enable` and `/ecotier:disable` write and remove the standing-request rules
  file; `/ecotier:off` and `/ecotier:on` pause and resume standing delegation in one session;
  `/ecotier:report` shows tokens and list-price cost per model.
- Benchmarks in `benchmarks/`, measured from 2026-11-30 to 2026-12-04 on development builds
  before this release, with Fable 5.2 at medium effort as the session model.
