#!/usr/bin/env python3
"""ecotier report: which model did the work in a Claude Code session, and what it cost.

Reads the session transcript that Claude Code already keeps on this machine
(~/.claude/projects/<project>/<session>.jsonl and its subagents/ folder), adds up the token
usage recorded for every API message, and prices it. It prints two tables: the last prompt,
then the whole session. It reads local files only. It makes no network access, writes nothing,
and needs only the Python standard library.

usage:
  python report.py                     the current session, as Claude Code names it
  python report.py --session <id>      a session by id
  python report.py <path-to.jsonl>     a transcript file
  python report.py --agents            also list every subagent under each table
"""
import collections
import glob
import json
import os
import re
import sys

# List prices in USD per million tokens, read on PRICES_DATE from PRICES_SOURCE.
# Columns: input, 5-minute cache write, 1-hour cache write, cache read, output.
# Edit this table when prices change. A model that is not listed is reported as "not priced".
PRICES_DATE = "2026-11-30"
PRICES_SOURCE = "https://platform.claude.com/docs/en/about-claude/pricing"
PRICES = {
    "claude-fable-5-2": (8.0, 10.0, 16.0, 0.20, 40.0),
    "claude-mythos-5-2": (8.0, 10.0, 16.0, 0.20, 40.0),
    "claude-opus-5-5": (4.0, 5.0, 8.0, 0.20, 20.0),
    "claude-sonnet-5-5": (2.0, 2.5, 4.0, 0.10, 10.0),
    "claude-haiku-5-5": (0.10, 0.125, 0.20, 0.01, 0.50),
}
# Claude Haiku 5.5 charges these prices for a request whose prompt is over 100,000 tokens.
HAIKU_LONG = (0.50, 0.625, 1.0, 0.05, 2.50)
HAIKU_LONG_OVER = 100000

# The transcript layout is Claude Code's own and is not documented. This is the version the
# script was written against and tested with.
TESTED_VERSION = "2.1.332"
ID_RE = re.compile(r"^[0-9a-fA-F-]{8,}$")
TOKEN_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
# This command's own invocation, as Claude Code records a slash command in the transcript.
REPORT_COMMAND = re.compile(r"<command-name>\s*/?(?:[\w.-]+:)*report\s*</command-name>")
# Text that Claude Code writes into a user turn on its own. Used only for transcripts that do
# not label who a turn came from.
NOT_TYPED = ("<task-notification", "[SYSTEM NOTIFICATION", "Another Claude session", "<system-reminder",
             "<local-command", "Caveat:", "[Request interrupted")


def price_key(model):
    """The PRICES key for a model id, or None. Matches the id or the id plus a suffix."""
    model = model or ""
    for key in PRICES:
        if model == key or model.startswith(key + "-") or model.startswith(key + "["):
            return key
    return None


def short(model):
    return (model or "unknown").replace("claude-", "")


def read_entries(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if isinstance(entry, dict):
                yield entry


def usages(path):
    """One (model, usage) pair per API message. A message spans several transcript lines."""
    seen = {}
    for entry in read_entries(path):
        if entry.get("type") != "assistant":
            continue
        message = entry.get("message") or {}
        usage = message.get("usage")
        if isinstance(usage, dict) and message.get("id"):
            seen[message["id"]] = (message.get("model"), usage)
    return list(seen.values())


def typed_prompt(entry):
    """The text of a prompt the user typed, or None for anything else in a user turn."""
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
        return None
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(content, str) or not content.strip():
        return None
    origin = entry.get("origin")
    if isinstance(origin, dict) and origin.get("kind"):
        return content if origin["kind"] == "human" else None
    return None if content.lstrip().startswith(NOT_TYPED) else content


def read_session(path):
    """Split the main transcript into prompts. Each holds the API messages that followed it."""
    prompts = [{"text": None, "time": "", "messages": {}, "tool_ids": set(), "is_report": False}]
    owner = {}
    facts = {"versions": set(), "labelled": 0}
    for entry in read_entries(path):
        if entry.get("version"):
            facts["versions"].add(str(entry["version"]))
        if entry.get("type") == "user" and isinstance(entry.get("origin"), dict):
            facts["labelled"] += 1
        text = typed_prompt(entry)
        if text is not None:
            prompts.append({"text": text, "time": entry.get("timestamp") or "", "messages": {},
                            "tool_ids": set(), "is_report": bool(REPORT_COMMAND.search(text))})
            continue
        if entry.get("type") != "assistant" or entry.get("isSidechain"):
            continue
        message = entry.get("message") or {}
        usage, mid = message.get("usage"), message.get("id")
        if not isinstance(usage, dict) or not mid:
            continue
        # A message belongs to the prompt it was first seen under.
        prompt = owner.setdefault(mid, prompts[-1])
        prompt["messages"][mid] = (message.get("model"), usage)
        for block in message.get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("id"):
                prompt["tool_ids"].add(block["id"])
    return prompts, facts


def cost(usage, key):
    """List-price cost in USD of one message's usage on the model `key`."""
    detail = usage.get("cache_creation") or {}
    write_1h = detail.get("ephemeral_1h_input_tokens", 0) or 0
    write_5m = max((usage.get("cache_creation_input_tokens", 0) or 0) - write_1h, 0)
    fresh = usage.get("input_tokens", 0) or 0
    read = usage.get("cache_read_input_tokens", 0) or 0
    out = usage.get("output_tokens", 0) or 0
    prices = PRICES[key]
    if key == "claude-haiku-5-5" and fresh + read + write_5m + write_1h > HAIKU_LONG_OVER:
        prices = HAIKU_LONG
    return (fresh * prices[0] + write_5m * prices[1] + write_1h * prices[2]
            + read * prices[3] + out * prices[4]) / 1e6


def tally(records, ceiling_key):
    """Totals per model id for a list of (model, usage) pairs."""
    per_model = collections.defaultdict(collections.Counter)
    for model, usage in records:
        if model == "<synthetic>":
            continue  # a message Claude Code wrote itself (an error notice), not an API reply
        row = per_model[model or "unknown"]
        row["messages"] += 1
        row["tokens"] += sum(usage.get(k, 0) or 0 for k in TOKEN_KEYS)
        key = price_key(model)
        if key is None:
            row["unpriced"] += 1
            continue
        row["cost"] += cost(usage, key)
        if ceiling_key:
            row["at_ceiling"] += cost(usage, ceiling_key)
    return per_model


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")


def find_session(session_id):
    """The transcript of exactly this session id. Never guesses another session."""
    projects = os.path.join(config_dir(), "projects")
    if not session_id:
        sys.exit(os.linesep.join([
            "ecotier report: could not tell which session this is, so no report was made.",
            "Claude Code did not pass a session id. Run it with the id or the file:",
            "  python report.py --session <session-id>",
            "  python report.py <path-to-session.jsonl>"]))
    hits = glob.glob(os.path.join(projects, "*", session_id + ".jsonl"))
    if len(hits) == 1:
        return hits[0]
    if not hits:
        sys.exit("ecotier report: no transcript found for session %s under %s" % (session_id, projects))
    sys.exit("ecotier report: more than one transcript matches session %s: %s"
             % (session_id, "; ".join(hits)))


def money(value):
    return "%.2f" % value


def plain(text, limit):
    """One printable line of a prompt: a slash command by name, other text cut to `limit`."""
    command = re.search(r"<command-name>\s*(\S+?)\s*</command-name>", text)
    if command:
        args = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        text = (command.group(1) + " " + (args.group(1) if args else "")).strip()
    text = " ".join(text.split()).encode("ascii", "replace").decode("ascii")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def print_table(main_tally, agents, ceiling_key, show_agents):
    """Print one table. Returns (session-model cost, delegated cost, unpriced message count)."""
    delegated = collections.defaultdict(collections.Counter)
    for _, per_model in agents:
        for model, row in per_model.items():
            delegated[model].update(row)
            delegated[model]["agents"] += 1
    header = ("who", "model", "agents", "tokens", "cost $", "at ceiling $", "price gap $")
    table = [header]

    def add(who, model, row, is_main):
        priced = price_key(model) is not None
        cost_text = money(row["cost"]) if priced else "not priced"
        if priced and ceiling_key:
            ceiling_text = money(row["at_ceiling"])
            saved_text = money(0.0) if is_main else money(row["at_ceiling"] - row["cost"])
        else:
            ceiling_text = saved_text = "-"
        table.append((who, short(model), "-" if is_main else str(row["agents"]),
                      "{:,}".format(row["tokens"]), cost_text, ceiling_text, saved_text))

    for model, row in sorted(main_tally.items(), key=lambda kv: -kv[1]["tokens"]):
        add("session", model, row, True)
    if not main_tally:
        table.append(("session", "-", "-", "0", money(0.0), money(0.0), money(0.0)))
    total = collections.Counter()
    for model, row in sorted(delegated.items(), key=lambda kv: -kv[1]["tokens"]):
        add("delegated", model, row, False)
        total.update(row)
    if delegated:
        table.append(("delegated", "total", str(len(agents)), "{:,}".format(total["tokens"]),
                      money(total["cost"]), money(total["at_ceiling"]) if ceiling_key else "-",
                      money(total["at_ceiling"] - total["cost"]) if ceiling_key else "-"))
    else:
        table.append(("delegated", "nothing", "0", "0", money(0.0), money(0.0), money(0.0)))
    widths = [max(len(r[c]) for r in table) for c in range(len(header))]
    for n, r in enumerate(table):
        print("  ".join(r[c].ljust(widths[c]) if c < 2 else r[c].rjust(widths[c]) for c in range(len(header))))
        if n == 0:
            print("  ".join("-" * w for w in widths))
    if show_agents and agents:
        print("")
        for description, per_model in agents:
            for model, row in per_model.items():
                if price_key(model) and ceiling_key:
                    detail = "$%.3f (at ceiling $%.3f)" % (row["cost"], row["at_ceiling"])
                elif price_key(model):
                    detail = "$%.3f" % row["cost"]
                else:
                    detail = "not priced"
                print("  %-10s %-44s %12s tok  %s" % (short(model), plain(description, 44),
                                                      "{:,}".format(row["tokens"]), detail))
    unpriced = sum(r["unpriced"] for r in main_tally.values()) + sum(r["unpriced"] for r in delegated.values())
    return sum(r["cost"] for r in main_tally.values()), total["cost"], unpriced


def main(argv):
    show_agents = "--agents" in argv
    args = [a for a in argv if a != "--agents"]
    session_id, path, explicit_path = os.environ.get("CLAUDE_CODE_SESSION_ID"), None, False
    i = 0
    while i < len(args):
        if args[i] == "--session" and i + 1 < len(args):
            # A placeholder that was not filled in is not a session id; keep the environment's.
            if ID_RE.match(args[i + 1]):
                session_id = args[i + 1]
            i += 2
        elif args[i] in ("-h", "--help"):
            print(__doc__.strip())
            return 0
        else:
            path = args[i]
            explicit_path = True
            i += 1
    if session_id and not ID_RE.match(session_id):
        session_id = None
    path = path or find_session(session_id)
    source = "file given on the command line" if explicit_path else "this session's id"
    if not os.path.isfile(path):
        sys.exit("ecotier report: not a file: %s" % path)

    prompts, facts = read_session(path)
    all_records = [pair for p in prompts for pair in p["messages"].values()]
    if not all_records:
        sys.exit("ecotier report: no model usage recorded in %s" % path)
    ceiling_model = collections.Counter(m for m, _ in all_records).most_common(1)[0][0]
    ceiling_key = price_key(ceiling_model)

    # Every subagent, with the tool call that started it and the time it began.
    agents = []
    for agent_path in sorted(glob.glob(os.path.join(os.path.splitext(path)[0], "subagents", "agent-*.jsonl"))):
        records = usages(agent_path)
        if not records:
            continue
        description, tool_id = "?", None
        meta_path = agent_path[:-len(".jsonl")] + ".meta.json"
        if os.path.isfile(meta_path):
            try:
                with open(meta_path, encoding="utf-8") as fh:
                    meta = json.load(fh)
                description, tool_id = meta.get("description") or "?", meta.get("toolUseId")
            except (ValueError, OSError):
                pass
        started = next((e.get("timestamp") for e in read_entries(agent_path) if e.get("timestamp")), "")
        # Startup: the input of the subagent's first request, before it has done any work.
        first_model, first_usage = records[0]
        input_only = dict(first_usage, output_tokens=0)
        agents.append({"description": description, "tool_id": tool_id, "started": started,
                       "tally": tally(records, ceiling_key),
                       "startup_tokens": sum(input_only.get(k, 0) or 0 for k in TOKEN_KEYS),
                       "startup_cost": cost(input_only, price_key(first_model)) if price_key(first_model) else 0.0})

    # The last prompt is the newest typed prompt that is not this report command.
    typed = [n for n, p in enumerate(prompts) if p["text"] is not None and not p["is_report"]]
    print("ecotier report")
    print("session: %s (chosen by: %s)" % (os.path.basename(path)[:-len(".jsonl")], source))
    print("session model (the ceiling): %s" % short(ceiling_model))
    print("")
    unpriced = 0
    if typed:
        index = typed[-1]
        last = prompts[index]
        later = [p["time"] for p in prompts[index + 1:] if p["text"] is not None and p["time"]]
        end = later[0] if later else ""

        def in_last(agent):
            if agent["tool_id"]:
                return agent["tool_id"] in last["tool_ids"]
            # No record of the call that started it: go by when it began.
            return bool(agent["started"]) and agent["started"] >= last["time"] and (not end or agent["started"] < end)

        last_agents = [(a["description"], a["tally"]) for a in agents if in_last(a)]
        every_call = set().union(*[p["tool_ids"] for p in prompts])
        unlinked = sum(1 for a in agents if not a["tool_id"] or a["tool_id"] not in every_call)
        print("LAST PROMPT: \"%s\"" % plain(last["text"], 90))
        if last["time"]:
            print("sent %s UTC, subagents started: %d" % (last["time"][:19].replace("T", " "), len(last_agents)))
        print("")
        unpriced += print_table(tally(last["messages"].values(), ceiling_key), last_agents,
                                ceiling_key, show_agents)[2]
    else:
        unlinked = 0
        print("LAST PROMPT: no typed prompt found before this report.")
    print("")
    print("SESSION TOTAL: %d prompt(s), %d subagent(s)" % (len(typed), len(agents)))
    print("")
    session_cost, delegated_cost, n = print_table(tally(all_records, ceiling_key),
                                                  [(a["description"], a["tally"]) for a in agents],
                                                  ceiling_key, show_agents)

    print("")
    print("How to read this:")
    print("- Columns. \"cost $\": what the tokens cost at list price on the model that used them.")
    print("  \"at ceiling $\": what the same tokens would cost on the session model (%s here)," % short(ceiling_model))
    print("  called the ceiling because work is never routed above it. \"price gap $\": at ceiling")
    print("  minus cost. For the session model's own work the two are equal, so the gap is 0.")
    print("- The price gap is NOT what delegating saved. It re-prices the subagents' tokens at the")
    print("  session model's rates, but the session model would not have used those tokens: it would")
    print("  have skipped every subagent's startup, the briefs and the reports. Delegating can cost")
    print("  MORE in total while this column shows a large gap. Measured 2026-11-30: a run with a gap")
    print("  of $3.15 cost $0.43 more than the same task done without delegating. Only running a")
    print("  task both ways tells you what delegating saved or cost; see benchmarks/README.md.")
    if agents:
        startups = [a["startup_tokens"] for a in agents]
        startup_cost = sum(a["startup_cost"] for a in agents)
        print("- Each subagent's first request reads its system prompt, tool list and instructions before")
        print("  any work is done. In this session that was {:,} tokens per subagent on average".format(
            int(round(sum(startups) / float(len(startups))))))
        print("  (smallest {:,}, largest {:,}): {:,} tokens and ${:.2f} in total at the subagents' own".format(
            min(startups), max(startups), sum(startups), startup_cost))
        if delegated_cost > 0:
            print("  prices, which is %.0f%% of the delegated cost. Inline work would not have paid it."
                  % (100.0 * startup_cost / delegated_cost))
        else:
            print("  prices. Inline work would not have paid it.")
    print("- The dollars are list prices, not a bill. On a subscription plan nothing here is what")
    print("  you were charged; the figures show relative weight.")
    if agents and session_cost + delegated_cost > 0:
        share = 100.0 * delegated_cost / (session_cost + delegated_cost)
        print("- Delegated work was %.0f%% of this session's list-price cost; the session model's own" % share)
        print("  work was the other %.0f%%. A long conversation makes the session's share large." % (100 - share))
    elif not agents:
        print("- Nothing was delegated in this session, so there is nothing to compare.")
    print("- The last prompt is the newest prompt you typed before this report. A subagent is counted")
    print("  under the prompt that started it, even if it finished later. Work this report command")
    print("  itself caused is in the session total only.")
    print("- Tokens count every request's input again, including cached input, so they are much")
    print("  larger than the text that was read or written.")
    print("- Prices: %s," % PRICES_SOURCE)
    print("  read %s. Edit the table at the top of scripts/report.py when they change." % PRICES_DATE)
    versions = sorted(facts["versions"])
    if versions != [TESTED_VERSION]:
        print("- This script reads Claude Code's own session files, whose layout is not documented. It was")
        print("  tested with Claude Code %s; this session was written by %s. If the layout"
              % (TESTED_VERSION, ", ".join(versions) or "an unknown version"))
        print("  changed, the last-prompt table is the part most likely to be wrong.")
    if not facts["labelled"]:
        print("- This transcript does not label which turns you typed, so prompts were told apart by")
        print("  their text. The last-prompt table may start at the wrong place.")
    if unlinked:
        print("- %d subagent(s) could not be linked to the prompt that started them. They were placed by" % unlinked)
        print("  start time, or left out of the last-prompt table. They are in the session total.")
    if not ceiling_key:
        print("- The session model %s is not in the price table, so no saving could be worked out." % short(ceiling_model))
    if n:
        print("- %d message(s) ran on a model that is not in the price table and are not priced." % n)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
