# Changelog

Every change to EcoTier gets a new version and an entry here, newest first. The version is set
in `.claude-plugin/plugin.json`, and Claude Code installs an update only when that version
changes.

Until 1.0.0, the middle number goes up when a rule, a command or the standing request changes
what Claude does, and the last number goes up for wording, documentation, tests and fixes that
do not.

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
