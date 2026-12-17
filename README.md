# EcoTier

EcoTier (`ecotier`) is a Claude Code skill that routes each unit of work to the cheapest model tier that can do it well, instead of running everything on the session model. It is an independent project and is not affiliated with or endorsed by Anthropic.

## What it does

- The session model is a ceiling. Work is routed to tiers below it, never above it.
- It has a size test. A subagent costs something to start (measured: $0.15 to $0.19 for Sonnet, about $0.02 for Haiku, at list prices), so small units stay with the session model, several small units share one subagent, and delegated work is checked by running its done-condition instead of being redone.
- It routes by how loudly a wrong answer would show up, not by how hard the task looks. Work with a runnable done-condition (tests, a linter, a grep that must return N hits) goes down a tier. Taste calls, ambiguous debugging, numeric tuning and cross-file invariants stay with the session model.
- High-stakes work never goes down a tier, however clear the task: schema changes and data migrations, authentication and security, payments, production incidents, and anything that cannot be undone.
- A subagent can hand a task back. Every brief ends with an `ESCALATE` line; if the subagent fills it in, or its check still fails, the part that is left is re-run once on the next tier up, and after a second hand-back the session model does it itself, in one full pass: if the check still fails after that, it stops and tells you.
- You can force one request onto one model by putting `@haiku`, `@sonnet`, `@opus`, `@fable` or `@mythos` in your prompt. The whole request then runs on that model and nothing is handed to any other: if it is the session's own model, no subagents are used; otherwise one subagent on that model does all of it, including when that model is above the session model.
- It gives a fixed role table for multi-agent fan-outs, a report template for subagent briefs (`references/subagent-report-template.md`), and a table of common excuses for not delegating, with counters.
- You choose which models it may use. `/ecotier:enable` asks, with Fable, Opus, Sonnet and Haiku all selected by default. It also offers Mythos if your account has it. If you leave a model out, work that would have gone to it goes to the next allowed tier above, never above the session model.
- Haiku gets work whose answer is a fact about the files: searches, inventories, running commands and reporting the output, bulk renames. Sonnet keeps work that needs a judgment about meaning: dedup, doc-sync, triage and looking for defects. One exception: checking code against its docstring or spec goes to Haiku when the subagent can run a check that counts what is still wrong. In 24 paired test runs (2026-11-30), Haiku matched Sonnet on search, inventory and run-and-report (9 of 9 exact each) and missed one pair in three dedup runs. The fixtures were small, so treat that as a floor, not a guarantee. The table is in `SKILL.md`.

| Session model | May route to |
|---|---|
| Mythos | Mythos, Opus, Sonnet, Haiku |
| Fable | Fable, Opus, Sonnet, Haiku |
| Opus | Opus, Sonnet, Haiku |
| Sonnet | Sonnet, Haiku |
| Haiku | Haiku |

Mythos and Fable cost the same per token, so they count as one tier. A Mythos session skips Fable and steps down to Opus first, and a Fable session never routes to Mythos.

## Two modes

- Installed only: the skill decides WHICH tier a subagent gets when Claude is already delegating. Installing it is not a request to spawn anything.
- With a standing request: if you turn on standing delegation (see Install), the skill also decides WHETHER to spawn. Claude then delegates without being asked per task.

## What it runs

Nothing on its own. The repository is Markdown, a manifest and one Python script. There are no hooks and no MCP servers. The script runs only when you type `/ecotier:report`. Nothing in the plugin makes network access or collects data. There is one opt-in exception: `/ecotier:enable-eco-fable` offers to install a second plugin, `ecotier-limits`, which has one hook. See [Save Fable usage](#save-fable-usage-optional). It only selects a model for Claude Code's own Agent tool. It does not proxy or redirect requests to any service.

It has seven commands, and each runs only when you type it. `/ecotier:enable` writes one file: your rules file, described under Install. `/ecotier:disable` deletes that same file, and the Eco-Fable file if there is one. `/ecotier:enable-eco-fable` and `/ecotier:disable-eco-fable` write and delete one small rules file, `~/.claude/rules/ecotier-eco-fable.md`, and install and uninstall the `ecotier-limits` plugin. `/ecotier:off` and `/ecotier:on` pause and resume standing delegation in the current session and change no file. `/ecotier:report` runs `scripts/report.py`, which reads the current session's transcript on your machine and prints a table; it writes nothing.

## What it does not do

- It does not override system or operator instructions that restrict subagents.
- It does not make Claude route above the session model.

## Cost note

**Every cost figure in this section was measured with Fable 5.2 as the session model, at medium effort** (Fable 5.2's default; the Sonnet and Haiku subagents also ran at their default, medium). The skill saves by moving work from the session model to cheaper models, so the saving depends on the price gap between them. Fable 5.2 costs twice as much as Opus 5.5 per input and output token, and Opus twice as much as Sonnet 5.5: a read handed from Fable to Sonnet becomes 75% cheaper, from Opus only 50%, while each subagent's startup cost stays the same. Less work also passes the size test: from Opus, a read goes to Sonnet only above about 5,000 lines, against 2,000 from Fable. **With Opus as the session model the saving is therefore likely smaller than shown here.** In a Sonnet session, the reading that went to Sonnet subagents in these tests would stay with the session, so that part of the saving would not happen. No other session model and no other effort level was measured.

Measured on 2026-11-30, on development builds before version 0.1.0: fresh headless sessions at list prices, each task run twice per seed, once with standing delegation and once without. Every run on both sides was fully correct, 32 of 32, so quality did not move. With the rules that are in version 0.1.0:

| Task | Pairs | Without the skill | With the skill | Saving |
|---|---|---|---|---|
| Four small jobs in a 65-file repository, author's full setup | 4 | $2.16 | $2.17 | 0% |
| The same four jobs, clean setup | 2 | $1.55 | $1.27 | 18% |
| Audit of 80 generated modules, about 9,000 lines | 4 | $2.90 | $2.21 | 24% |
| Audit of 240 generated modules, about 26,600 lines of code that repeats | 2 | $2.42 | $2.29 | 5% |
| Audit of 160 hand-written modules, about 19,000 lines | 4 | $7.31 | $3.54 | 52% |
| **All 16 pairs together** | **16** | **$57.44** | **$38.81** | **32%** |

Costs are the mean per run, except in the last row, which adds up all 32 runs.

- **Average saving per run: 21%** (median 18%). 14 of the 16 pairs were cheaper with the skill and 2 were dearer, by 8% and 28%; the range was from 57% cheaper to 28% dearer.
- **On the combined bill: 32%,** higher than the average because the largest saving came on the most expensive task.
- **It depends on how much has to be read.** On the small jobs nothing was delegated, so the difference there is noise. On the 240-module audit the session found a script that grouped the repeated code, delegated nothing and saved little. On the 80- and 160-module audits Sonnet subagents did the reading. These averages are for this mix of five tasks, not a forecast for yours.
- **Time:** the 80-module audit took about twice as long with delegation (285 seconds against 149); the 160-module audit took the same time (400 against 406).

Since 2026-12-02 an audit like the last one goes to Haiku instead of Sonnet when the subagent can run a check that counts what is still wrong. On 13 repositories run both ways this cost 30% less than the Sonnet routing ($1.66 against $2.38 per run, cheaper in all 13), all 26 sessions were fully correct, and it took about two minutes longer. That task was not run without the skill, so this is a saving over the skill's earlier routing, not over working without it.

Not counted above: earlier versions of the rules, each changed because of its result.

| Earlier version | Task | Result |
|---|---|---|
| No size test: four small jobs went to four subagents | four small jobs | 32% dearer |
| Before "use the fewest subagents": two to four subagents | 80-module audit | 7% cheaper |
| Before "method before model": three subagents read what a script could group | 240-module audit | 70% dearer |
| The reading sent to Haiku with no check to run | 160-module audit | 67% cheaper, but only 2 of 4 runs fully correct |

The Haiku routing was reverted: the other two runs missed 1 and 2 of their 40 wrong functions. Raising Haiku's effort to `xhigh` did not make it cheaper than Sonnet either: in 8 runs each it missed 2 of 320 wrong functions for $1.42 a run, against 3 of 320 for $1.47 from Sonnet at its default, and it took five times as long. Ten more Haiku runs briefed directly, whole or split in half, did no better (4 of 10), so the misses are Haiku's own and not a briefing fault. You can still ask for it yourself with `@haiku`.

The other rules were checked too, from 2026-11-30 to 2026-12-04:

- **High-stakes code stays with the session.** Billing, tax, finance and access code was never edited by a subagent in 8 of 8 runs. The session made every such fix in 6; in 2, some edits could not be traced to either side.
- **A model tag runs the whole request on that model** in 5 of 5 runs, including a model above the session's.
- **A subagent hands back instead of guessing.** 6 of 6 subagents left undone a part they lacked the information for and said so. 10 of 10 Haiku subagents given a test nobody could pass left the tests alone, did not fake a pass and reported the failure.
- **A hand-back is re-run one tier up.** With the hand-back described in the prompt: 2 of 2. Live, with nothing in the prompt about it: in a 160-module audit with a check that prints only how many functions are still wrong, Haiku subagents left one or two unfound in 3 of 3 sessions run with the skill as published. Two sessions re-ran the remaining search on Sonnet, which found them; the third finished the one remaining function itself, as the rule allows for a leftover that small. All three ended fully correct. This rests on one repository in which Haiku keeps misjudging the same function. From Sonnet the re-run went to Opus in 3 of 3 sessions given a check that can never pass; the one that ran to the end then searched itself and told the user plainly that the check still failed. No task was found that Sonnet fails and Opus repairs. Sonnet alone finished everything built to make it fail: 24 subtler wrong functions, two sets of six hard algorithm problems, a 350-test spreadsheet engine, and nine debugging and cross-file tasks with no check to run (45 of 45 sessions). On three tuning tasks its settings passed every hidden test in 13 of 14 sessions; the fourteenth ran out of time on a task whose requirement turned out to be unreachable, which Sonnet reported and Opus did not notice.
- **Haiku with a check that counts what remains.** The skill sends such an audit to Haiku. It was fully correct in 22 of 22 live sessions (Sonnet routing: 14 of 14); its cost is under Cost note above. A re-run on Sonnet was needed in 0 of 15 repositories not picked for it, and in 3 of 7 sessions on the one repository picked because Haiku fails there; such a session cost about $3.50, which is more than Sonnet routing. Without such a check the audit goes to Sonnet.
- **Size and difficulty did not stop Haiku** in any test: it solved all 8 hard exercises and wrote a 1,932-line interpreter that passed every test.

These are 1 to 22 runs each.

Method, limits and every number are in `benchmarks/README.md`.

## Install

From the plugin marketplace, in one command (Claude Code v2.1.292 or later):

```
claude plugin install ecotier --marketplace denis-kras/plugins
```

Or in two steps:

```
claude plugin marketplace add denis-kras/plugins
claude plugin install ecotier@denis-kras
```

Or without a marketplace, clone the repository into your personal skills folder, so that the file ends up at `~/.claude/skills/ecotier/SKILL.md`:

```
git clone https://github.com/denis-kras/ecotier ~/.claude/skills/ecotier
```

Then start a new Claude Code session.

**Recommended: turn on auto-update.** Claude Code leaves auto-update off for third-party marketplaces such as this one, so without it you keep the version you installed until you update by hand. In a session, run `/plugin`, open the **Marketplaces** tab, select `denis-kras` and turn auto-update on. Claude Code never updates a clone; run `git pull` in it instead. See [Updates](#updates).

### Turn on standing delegation (optional, once per machine)

In a Claude Code session, run:

```
/ecotier:enable
```

The command first asks which models work may be routed to: Fable, Opus, Sonnet and Haiku, all selected by default. Mythos is offered too when your account has it. A plugin cannot read your subscription's model list, so the command goes by what the session shows: it offers Mythos when the session itself runs on Mythos or when the subagent tool lists it. It then writes `references/standing-request.md` from this repository to `~/.claude/rules/ecotier.md`, with your choice on the line that starts `Models I allow:`. User-level rules load in every project. It changes nothing else. Start a new session afterwards.

Run the command again at any time to change the models. If the file already exists and only the models line differs, the command updates that line. If you edited anything else in the file, it shows you the difference and asks before replacing it.

Without a rules file, or without that line, every model the session offers is allowed.

Claude Code treats files under `~/.claude` as sensitive, so it asks you to approve the write. If the write is blocked, create the file by hand as described below.

- The file is your own instruction to Claude. Read `references/standing-request.md` first to see exactly what you are asking for, and edit your copy if you want it worded differently.
- You can also create the file by hand: copy `references/standing-request.md` to `~/.claude/rules/ecotier.md` yourself, and delete from the `Models I allow:` line any model you do not want.
- The file is per machine. Repeat this on each computer where you want standing delegation.
- To turn it off completely, run `/ecotier:disable`. It removes `~/.claude/rules/ecotier.md` and the Eco-Fable file, if there is one; if you edited the file, it shows you the difference and asks first. Standing delegation stops in that session straight away and in every new session. The skill stays installed. Run `/ecotier:enable` to turn it back on.

### Pause it in one session

Sometimes you want one request handled directly, without delegation.

```
/ecotier:off
```

pauses standing delegation in the current session. Claude does the work itself until you run:

```
/ecotier:on
```

To pause it for a single request, type the request after the command:

```
/ecotier:off fix the typo in the README title
```

Standing delegation applies again from your next message. These commands change no file and affect only the session you run them in. Only you can run them; Claude cannot switch them on its own. A paused session may forget the pause if the conversation gets long enough to be compacted, so run `/ecotier:off` again if you see it delegating.

### Save Fable usage (optional)

**Why this mode exists.** On Max and Ultra plans and on premium seats, Fable has a limit of its own inside the weekly limit: at most 50% of the week's usage can go to Fable (checked 2026-12-17). The other models draw on the same weekly total, and Fable uses it up faster than they do. So there are two ways to run out:

- **The Fable limit fills first.** You still have weekly usage left, but only for other models. Every piece of work Fable hands to Sonnet or Haiku then leaves more Fable for the work that needs it, even when the hand-off costs more in total.
- **The weekly total fills first.** Saving Fable no longer helps, because the extra usage on other models comes out of the same total.

EcoTier's normal rule keeps small pieces of work with the session model, because starting a subagent has a cost. That is right for the total and wrong when Fable is the limit you hit first. Eco-Fable mode covers that case: it checks which limit is further along and delegates small pieces too only while it is the Fable one. To turn it on, run:

```
/ecotier:enable-eco-fable
```

The command writes one small rules file. **It then asks whether to install a second plugin, `ecotier-limits`.** A plugin can get your plan's usage figures only by asking Claude Code for them, and only a hook can do that without an approval prompt on every task. EcoTier has no hooks, so the hook lives in this add-on.

- **Yes:** Claude Code asks your permission to run the install command. It records the plugin in your `settings.json`, as it does for every plugin, and adds the `denis-kras` marketplace there if you don't have it. The mode then saves Fable only while more of your Fable limit is used than of your weekly total.
- **No:** nothing is installed. The mode saves Fable on every task without looking at the figures. The other models then use more of the weekly total, which can run out while Fable still has room, for example the week at 100% with Fable at 60%.

Run the command again at any time to change your answer.

In a Fable session, Claude then goes by which of your two limits is further along:

- More of the Fable limit is used: it also delegates small units, grouped into one brief, whenever that uses less Fable, even if the total is higher.
- More of the weekly total is used: saving Fable would not help, so it delegates as it does without the mode.

The mode is off by default, and only this command turns it on. It needs standing delegation, does nothing in sessions on other models, and stays on until you run `/ecotier:disable-eco-fable`, which also uninstalls `ecotier-limits`.

**What `ecotier-limits` does.** With each prompt you send, its script tells the session which limit is further along. To read the figures it makes one small Claude Code call on Haiku (a one-word reply, about $0.001 at list price), at most once in 5 minutes. Claude Code makes that call with its own sign-in; the script reads no token and contacts nothing itself. While the mode is off it does nothing. It needs `sh`, which macOS and Linux have and which comes with Git for Windows. It starts working in the session after the one where you ran the command.

**If a reply starts with 🔴**, the figures could not be read. The mode still works: it saves Fable on that task, as it did before version 0.4.0. The line says why:

| The line says | What it means |
|---|---|
| the ecotier-limits plugin gave no usage figures | The add-on is not installed or is disabled, or its hook could not run (on Windows: Git for Windows is missing). Run `/ecotier:enable-eco-fable` again and start a new session. This line does not appear if you answered no to the plugin. |
| the `claude` command was not found on PATH | The script could not start Claude Code. |
| the test call to Claude Code failed with exit code … | The small call returned an error, which the line quotes. |
| the test call to Claude Code did not finish in 45 seconds | The call timed out. It is tried again 5 minutes later. |
| Claude Code sent no usage figures | They come only with a Pro, Max or Ultra sign-in. |
| sent no weekly figure, no model limit, or N model limits | The usage report did not have the layout the script knows. These two figures are not in Claude Code's documented output, so an update can change them. Please open an issue. |

Measured on 2026-12-17 on one task of four small jobs, one session per case, all correct: with Fable further along Claude delegated to one Sonnet subagent, with the week further along it delegated nothing, and with no figures it delegated and showed the red line.

Measured on 2026-12-16 on one task of four small jobs, four pairs: 27% less Fable, 4% lower total cost, about twice as slow, every run correct.

## Updates

The version is in `.claude-plugin/plugin.json`, and `CHANGELOG.md` lists what each version changed. Claude Code installs an update only when that version changes, and installs it by itself only when auto-update is on for the marketplace (see Install). Otherwise, update by hand with

```
claude plugin update ecotier@denis-kras
```

or with **Update now** on the plugin's page in the **Installed** tab of `/plugin`. If you cloned the repository instead, run `git pull` in it.

Each version is also published as a release on GitHub, with its changelog entry. To be told when one comes out, open the repository on GitHub, choose **Watch**, then **Custom**, and select **Releases**.

Your rules file, `~/.claude/rules/ecotier.md`, is your own copy and does not change when the plugin updates. When the changelog says a version changed the standing request, run `/ecotier:enable` again: it shows you the differences and asks before replacing your file.

## See what was delegated and what it cost

Every note the skill adds to a reply starts with `ecotier notes:`: which model got which task, what was kept and why, a request that ran on a tagged model, a hand-back, a re-run one tier up. Anything without that heading is the answer to your request.

For tokens and cost, in a session, run:

```
/ecotier:report
```

It prints two tables: first your last prompt, then the whole session. Each shows which model did the work, how many tokens each used, what that costs at list prices, and what the delegated work would have cost on the session model. Add `--agents` to list every subagent under each table. For example:

```
LAST PROMPT: "yes"
sent 2026-11-29 22:32:32 UTC, subagents started: 24

who        model       agents     tokens  cost $  at ceiling $  price gap $
---------  ----------  ------  ---------  ------  ------------  -----------
session    fable-5-2        -  4,795,782    5.02          5.02     0.00
delegated  haiku-5-5       12  3,682,735    0.15         10.46    10.31
delegated  sonnet-5-5      12  2,438,198    1.77          6.71     4.94
delegated  total           24  6,120,933    1.92         17.17    15.25

SESSION TOTAL: 35 prompt(s), 31 subagent(s)

who        model       agents      tokens  cost $  at ceiling $  price gap $
---------  ----------  ------  ----------  ------  ------------  -----------
session    fable-5-2        -  42,823,196   46.95         46.95     0.00
delegated  sonnet-5-5      19   7,880,830    4.58         17.00    12.42
delegated  haiku-5-5       12   3,682,735    0.15         10.46    10.31
delegated  total           31  11,563,565    4.73         27.47    22.73
```

The last prompt is the newest prompt you typed before the report command. A subagent is counted under the prompt that started it, even if it finished later.

The columns: `cost $` is what the tokens cost at list price on the model that used them. `at ceiling $` is what the same tokens would cost on the session model, which the skill calls the ceiling because work is never routed above it. `price gap $` is the difference.

The report explains the columns and prints these cautions under the tables every time:

- The price gap is not what delegating saved. It re-prices the subagents' tokens at the session model's rates, but the session model would not have used those tokens: it would have skipped each subagent's startup, the briefs and the reports. Delegating can cost more in total while this column shows a large gap. In one measured run the gap was $3.15 and the run cost $0.43 more than the same task done without delegating. Only running a task both ways shows what delegating saved or cost.
- It states the startup cost: the tokens each subagent's first request reads (system prompt, tool list, instructions) before any work is done, as an average per subagent and a total. In one measured session this averaged about 42,000 tokens per subagent (from 4,296 to 75,155) and came to 36% of the delegated cost.
- The dollars are list prices, not a bill. On a subscription plan they are not what you were charged; they show relative weight.
- It states what share of the session's cost was delegated. In a long conversation the session model's own work is most of the cost.
- Token counts include every request's input again, cached input too, so they are much larger than the text read or written.
- Prices come from a dated table at the top of `scripts/report.py`. Edit it when prices change. A model that is not in the table is shown as "not priced".

The report reads Claude Code's own session files. Their layout is not documented and can change in an update. The script was written against and tested with Claude Code 2.1.332 on Windows. When a session was written by another version, or the script cannot find the markers it relies on, it says so under the tables. If the layout changes, the last-prompt table is the part most likely to be wrong; the session total depends on less.

The report needs Python 3. It reads the transcript Claude Code keeps under `~/.claude/projects/`, and only the current session's: if it cannot tell which session it is in, it stops with an error instead of picking another one. You can also run the script yourself: `python scripts/report.py --help`.

## Check that it works

Start a new session and ask: "what's your model routing policy?" With the rules file in place, the answer should name the ceiling rule and the standing request.

## Files

- `SKILL.md`: the skill itself.
- `references/subagent-report-template.md`: the report template for subagent briefs, with notes on each line.
- `references/field-notes.md`: the long form of the skill, with the cases and measurements behind each rule. Not loaded during routing.
- `references/standing-request.md`: the text of the standing request that `/ecotier:enable` copies into your rules file.
- `commands/enable.md`: the `/ecotier:enable` command.
- `commands/disable.md`: the `/ecotier:disable` command.
- `commands/off.md`, `commands/on.md`: the per-session pause and resume commands.
- `commands/enable-eco-fable.md`, `commands/disable-eco-fable.md`: the commands that turn Eco-Fable mode on and off.
- `references/eco-fable.md`: the text that `/ecotier:enable-eco-fable` copies into its rules file.
- `commands/report.md`: the `/ecotier:report` command.
- `tests/test_report.py`: tests for the report script. `tests/test_version.py`: checks that the version in `plugin.json` is the newest entry in `CHANGELOG.md`. `tests/test_eco_fable.py`: checks that only its own command turns Eco-Fable mode on, and that only that command installs the add-on. Run them all with `python -m pytest tests`.
- `benchmarks/`: three benchmark tasks of delegation on against off, their results, and a corpus of 166 small test modules (1.7 MB). Not used at runtime.
- `scripts/report.py`: the report script. Python standard library only; reads local transcripts, no network access.
- `.claude-plugin/plugin.json`: the plugin manifest.
- `README.md`: this file.
- `CHANGELOG.md`: what each version changed.
- `LICENSE`: the MIT licence text.

## Reporting problems

Open an issue on the GitHub repository. This includes security concerns.

## License

MIT. See `LICENSE`.
