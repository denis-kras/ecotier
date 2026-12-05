---
description: Turn standing delegation back on in this session after /ecotier:off
disable-model-invocation: true
---

The user ran `/ecotier:on`. Standing delegation is back in force in this session, exactly as the
user's rules file (`~/.claude/rules/ecotier.md`) states. Any earlier `/ecotier:off` in this
session no longer applies.

If no such rules file is loaded in this session, say so instead, and tell the user that
`/ecotier:enable` creates it.

Reply with one short line. Do nothing else. This changes no file.
