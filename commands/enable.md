---
description: Turn on standing delegation and choose which models it may use, by creating your own rules file at ~/.claude/rules/ecotier.md
disable-model-invocation: true
---

# Turn on standing delegation

The user ran this command to opt in to standing delegation on this machine, or to change which
models it may use. Do exactly the steps below and nothing else.

1. Read the template at `${CLAUDE_PLUGIN_ROOT}/references/standing-request.md`. One line in it
   starts with `- Models I allow:`. That is the models line.
2. The target is the file `.claude/rules/ecotier.md` inside the user's home directory
   (`~/.claude/rules/ecotier.md`; on Windows `%USERPROFILE%\.claude\rules\ecotier.md`). If it
   exists, read it and note the models on its models line, if it has one.
3. Work out which models to offer. Fable, Opus, Sonnet and Haiku are always offered. Offer
   Mythos as well only if this account has it, which you can tell in one of two ways: this
   session is running on a Mythos model, or `mythos` is one of the values your subagent tool
   accepts for its `model` parameter. If neither is true, do not offer Mythos and do not mention
   it. Do not guess from the user's plan name.
4. Ask the user which of the offered models work may be routed to.
   - Use a multiple-choice question that allows several answers if the harness offers one;
     otherwise ask in plain text. If the question tool takes fewer choices than there are
     models, ask two questions: one for Mythos and Fable, one for Opus, Sonnet and Haiku.
   - Say that every offered model is selected by default, and that they should leave out any
     model they do not want used. If the target already has a models line, say which models it
     lists now.
   - If Mythos is offered, say that Mythos and Fable cost the same, so a Mythos session never
     routes work to Fable and a Fable session never routes work to Mythos.
   - Treat "all", "default" or an empty answer as every offered model.
   - At least one model must remain. If the answer leaves none, ask again.
5. Build the new file text: the template exactly as it is, except that the models line lists the
   chosen models, lowercase, comma-separated, in the order mythos, fable, opus, sonnet, haiku. Do
   not reword, shorten or add to anything else.
6. Write it.
   - Target does not exist: create the `rules` folder if needed and write the new text.
   - Target exists and differs from the template only on the models line: write the new text. If
     it already equals the new text, tell the user nothing changed.
   - Target exists and differs anywhere else: the user has edited it, or it comes from an older
     version. Show the differences and ask whether to replace their file. Do not overwrite it
     without a clear yes.
7. Tell the user, in a few lines:
   - the full path of the file, and which models it now allows;
   - that it is their own instruction file, and they can edit it;
   - that it applies to new sessions, so this session needs a restart to pick it up;
   - that running `/ecotier:enable` again changes the models;
   - that `/ecotier:disable` turns standing delegation off and removes the file, and that
     `/ecotier:off` pauses it for one session only.

Do not change any other file. Do not edit `CLAUDE.md` or any settings file.
