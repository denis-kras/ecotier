---
description: Turn standing delegation off completely by removing your rules file at ~/.claude/rules/ecotier.md
disable-model-invocation: true
---

# Turn standing delegation off

The user ran this command to turn standing delegation off on this machine. Do exactly the steps
below and nothing else.

1. The target is the file `.claude/rules/ecotier.md` inside the user's home directory
   (`~/.claude/rules/ecotier.md`; on Windows `%USERPROFILE%\.claude\rules\ecotier.md`).
2. If the target does not exist, tell the user standing delegation is already off on this machine,
   and go to step 4.
3. If the target exists, compare it with the template at
   `${CLAUDE_PLUGIN_ROOT}/references/standing-request.md`.
   - Identical, or different only on the line that starts `- Models I allow:`: delete the target.
   - Different anywhere else: the user has edited it. Tell them their own wording will be lost, show the
     differences, and ask whether to delete it. Do not delete it without a clear yes.
4. If `ecotier-eco-fable.md` is in the same `rules` folder, it has no effect without standing
   delegation. Compare it with `${CLAUDE_PLUGIN_ROOT}/references/eco-fable.md`: delete it if it is
   identical or differs only by a last line starting `- Without limits check:`; if it differs
   anywhere else, show the differences and ask first. If you deleted it, also run exactly `claude plugin uninstall ecotier-limits@denis-kras`, once; if that says the plugin is
   not installed, there was nothing to remove. Delete nothing else, and leave the `rules` folder
   alone.
5. From now on in this session, treat the standing request as absent: do the work at the session
   model and do not spawn subagents to route it to cheaper tiers, unless a message asks for one.
6. Tell the user, in a few lines:
   - the full path of each file that was removed, or that there was none, and whether the plugin
     `ecotier-limits` was uninstalled;
   - that standing delegation is off in this session from now on, and in every new session;
   - that the `ecotier` skill is still installed and still picks a tier when Claude delegates;
   - that `/ecotier:enable` turns standing delegation back on.

Do not change any other file. Do not edit `CLAUDE.md` or any settings file.
