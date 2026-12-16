---
description: Save Fable usage by delegating small units too, even when that costs more in total (Fable sessions only)
disable-model-invocation: true
---

# Turn on Eco-Fable mode

The user ran this command to turn Eco-Fable mode on for this machine. Do exactly the steps below
and nothing else.

1. Read the template at `${CLAUDE_PLUGIN_ROOT}/references/eco-fable.md`.
2. The target is the file `.claude/rules/ecotier-eco-fable.md` inside the user's home directory
   (on Windows `%USERPROFILE%\.claude\rules\ecotier-eco-fable.md`).
   - It does not exist: create the `rules` folder if needed and write the template exactly as it is.
   - It exists and equals the template: change nothing.
   - It exists and differs: show the differences and ask whether to replace it. Do not overwrite
     it without a clear yes.
3. Check whether `.claude/rules/ecotier.md` exists in the same home directory. Do not create or
   change it.
4. From now on in this session, treat the mode as on.
5. Tell the user, in a few lines:
   - the full path of the file;
   - that the mode is on in this session from now on and in every new session, and acts only when
     the session runs on Fable;
   - that other models will use more, and that on subscription plans they draw on the same weekly
     total as Fable;
   - if `ecotier.md` does not exist, that the mode has no effect until `/ecotier:enable` turns
     standing delegation on;
   - that `/ecotier:disable-eco-fable` turns it off.

Do not change any other file. Do not edit `CLAUDE.md` or any settings file.
