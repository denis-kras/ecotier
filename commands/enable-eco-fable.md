---
description: Save Fable usage by delegating small units too, while Fable is the tighter of your two limits (Fable sessions only). Installs the add-on plugin ecotier-limits
disable-model-invocation: true
---

# Turn on Eco-Fable mode

The user ran this command to turn Eco-Fable mode on for this machine. Do exactly the steps below
and nothing else.

1. Read the template at `${CLAUDE_PLUGIN_ROOT}/references/eco-fable.md`.
2. The target is the file `.claude/rules/ecotier-eco-fable.md` inside the user's home directory
   (on Windows `%USERPROFILE%\.claude\rules\ecotier-eco-fable.md`).
   - It does not exist: create the `rules` folder if needed and write the template exactly as it is.
   - It exists and equals the template, or differs only by a last line starting
     `- Without limits check:`: change nothing yet.
   - It exists and differs anywhere else: show the differences and ask whether to replace it. Do
     not overwrite it without a clear yes.
3. Check whether `.claude/rules/ecotier.md` exists in the same home directory. Do not create or
   change it.
4. Ask the user whether to install the add-on plugin `ecotier-limits`, and wait for the answer.
   Tell them this, briefly, before they choose:
   - A plugin gets the plan's usage figures only by asking Claude Code for them, and only a hook
     can do that without an approval prompt on every task. So the figures need this second
     plugin: one hook that makes one small Haiku call, at most once in 5 minutes.
   - With it, the mode saves Fable only while more of the Fable limit is used than of the weekly
     total.
   - Without it, the mode saves Fable on every task and never looks at the figures. The other
     models then use more of the weekly total, which can run out while Fable still has room, for
     example the week at 100% with Fable at 60%.
   - Installing it makes Claude Code ask for permission to run the install command, and records
     the plugin, and the `denis-kras` marketplace if it is new, in the user's Claude Code settings.

   **Yes:** run exactly this command, once:
   `claude plugin install ecotier-limits --marketplace denis-kras/plugins`
   - It says the plugin was installed, or is already installed: if the target ends with a line
     starting `- Without limits check:`, remove that line.
   - It fails, or the user refuses the permission: do not run it again and do not try another
     way. Keep its message for step 6.

   **No:** install nothing. Make the target end with exactly this line, adding it if it is not
   there:

   ```
   - Without limits check: I chose not to install the `ecotier-limits` plugin. Save Fable on every
     task, and show no red line about it.
   ```

   Then run exactly `claude plugin uninstall ecotier-limits@denis-kras`, once, in case an earlier
   run installed it; if that says the plugin is not installed, there was nothing to remove.
5. From now on in this session, treat the mode as on.
6. Tell the user, in a few lines:
   - the full path of the file;
   - after a no: that the mode saves Fable on every task without checking the limits, so the
     weekly total can run out first, and that running this command again offers the plugin again;
   - after a yes: that the plugin `ecotier-limits` is installed and starts working in a new session, or in this
     one after `/reload-plugins`; that with each prompt it tells the session whether the weekly
     total or the Fable limit is further along; and that to read those figures it makes one small
     Haiku call, at most once in 5 minutes;
   - if the install failed instead: what the command said, that until the plugin is installed the
     mode saves Fable on every task and each reply starts with a red line saying so, and that the
     command above installs it;
   - that the mode is on in this session from now on and in every new session, and acts only when
     the session runs on Fable;
   - that other models will use more, and that on subscription plans they draw on the same weekly
     total as Fable;
   - if `ecotier.md` does not exist, that the mode has no effect until `/ecotier:enable` turns
     standing delegation on;
   - that `/ecotier:disable-eco-fable` turns it off.

Apart from that install or uninstall, do not change any other file. Do not edit `CLAUDE.md` or any settings
file.
