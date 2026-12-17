---
description: Turn Eco-Fable mode off and go back to the normal size test
disable-model-invocation: true
---

# Turn off Eco-Fable mode

The user ran this command to turn Eco-Fable mode off on this machine. Do exactly the steps below
and nothing else.

1. The target is the file `.claude/rules/ecotier-eco-fable.md` inside the user's home directory
   (on Windows `%USERPROFILE%\.claude\rules\ecotier-eco-fable.md`).
   - It does not exist: the mode is already off; go to step 2.
   - It equals `${CLAUDE_PLUGIN_ROOT}/references/eco-fable.md`, or differs only by a last line
     starting `- Without limits check:`: delete it.
   - It differs: show the differences and ask whether to delete it. Do not delete it without a
     clear yes.
2. Unless the user chose to keep that file, remove the add-on plugin. Run exactly this command,
   once: `claude plugin uninstall ecotier-limits@denis-kras`. If it says the plugin is not
   installed, there was nothing to remove. Do not try another way.
3. In the same `.claude` folder, delete the file `ecotier-limits` and the empty folder
   `ecotier-probe`, if they exist. The plugin kept its last reading there.
4. From now on in this session, use the skill's normal size test.
5. Tell the user, in a few lines, which file was removed, or that there was none; whether the
   plugin `ecotier-limits` was uninstalled; and that standing delegation itself is unchanged.

Delete only what these steps name. Do not change any other file.
