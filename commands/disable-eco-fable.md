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
   - It equals `${CLAUDE_PLUGIN_ROOT}/references/eco-fable.md`: delete it.
   - It differs: show the differences and ask whether to delete it. Do not delete it without a
     clear yes.
2. From now on in this session, use the skill's normal size test.
3. Tell the user, in one or two lines, which file was removed, or that there was none, and that
   standing delegation itself is unchanged.

Delete only that one file. Do not change any other file.
