"""Tests for scripts/report.py. Every test builds synthetic transcripts and runs the script as a subprocess.

Set REPORT_PY to point the tests at another copy of the script (used for positive controls).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

DEFAULT_REPORT = Path(__file__).resolve().parent.parent / "scripts" / "report.py"
REPORT = Path(os.environ.get("REPORT_PY") or DEFAULT_REPORT)

VERSION = "2.1.332"
SID = "11111111-aaaa-bbbb-cccc-000000000001"
OTHER_SID = "22222222-aaaa-bbbb-cccc-000000000002"
REPORT_CMD = ("<command-message>ecotier:report</command-message>\n"
              "<command-name>/ecotier:report</command-name>")

FABLE, OPUS, SONNET, HAIKU = ("claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5")


# ---------------------------------------------------------------- builders

def T(minute, second=0):
    return "2026-01-01T10:%02d:%02d.000Z" % (minute, second)


def usage(inp=0, cc=0, cr=0, out=0, h1=0):
    return {"input_tokens": inp, "cache_creation_input_tokens": cc, "cache_read_input_tokens": cr,
            "output_tokens": out,
            "cache_creation": {"ephemeral_5m_input_tokens": cc - h1, "ephemeral_1h_input_tokens": h1}}


def typed(text, ts, origin="human", version=VERSION):
    entry = {"type": "user", "timestamp": ts, "version": version,
             "message": {"role": "user", "content": text}}
    if origin:
        entry["origin"] = {"kind": origin}
    return entry


def tool_result(ts, tool_id="toolu_1", version=VERSION):
    return {"type": "user", "timestamp": ts, "version": version,
            "message": {"role": "user",
                        "content": [{"type": "tool_result", "tool_use_id": tool_id, "content": "ok"}]}}


def assistant(mid, model, us, ts, tool_ids=(), version=VERSION):
    return {"type": "assistant", "timestamp": ts, "version": version,
            "message": {"id": mid, "model": model, "usage": us,
                        "content": [{"type": "tool_use", "id": t, "name": "Agent", "input": {}}
                                    for t in tool_ids]}}


def agent(name, entries, description="some task", tool_id="toolu_1", meta=True):
    """A subagent: (name, entries, meta dict or None)."""
    return (name, entries, {"description": description, "toolUseId": tool_id} if meta else None)


def write_jsonl(path, entries):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")


def make_session(tmp_path, entries, agents=(), sid=SID, project="proj-a"):
    cfg = tmp_path / "cfg"
    proj = cfg / "projects" / project
    write_jsonl(proj / (sid + ".jsonl"), entries)
    for name, a_entries, meta in agents:
        sub = proj / sid / "subagents"
        write_jsonl(sub / ("agent-%s.jsonl" % name), a_entries)
        if meta is not None:
            (sub / ("agent-%s.meta.json" % name)).write_text(json.dumps(meta), encoding="utf-8")
    return cfg


def run(cfg, args=(), env_session=None):
    env = os.environ.copy()
    env.pop("CLAUDE_CODE_SESSION_ID", None)
    env["CLAUDE_CONFIG_DIR"] = str(cfg)
    env["PYTHONIOENCODING"] = "utf-8"
    if env_session is not None:
        env["CLAUDE_CODE_SESSION_ID"] = env_session
    return subprocess.run([sys.executable, "-B", str(REPORT)] + list(args), env=env, cwd=str(cfg),
                          capture_output=True, text=True, encoding="utf-8", timeout=120)


def run_ok(cfg, args=(), env_session=SID):
    proc = run(cfg, args, env_session)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return proc.stdout


def sections(out):
    """(text before 'SESSION TOTAL', text after it)."""
    head, tail = out.split("SESSION TOTAL", 1)
    return head, tail


def rows(part):
    """Table rows of a section as lists of 7 cells."""
    result = []
    for line in part.splitlines():
        if line.startswith(("session ", "delegated ")):
            cells = re.split(r"\s{2,}", line.strip())
            if len(cells) == 7:
                result.append(cells)
    return result


def row(part, who, model):
    found = [r for r in rows(part) if r[0] == who and r[1] == model]
    assert len(found) == 1, "no unique %s/%s row in:\n%s" % (who, model, part)
    return found[0]


def simple(model, us, version=VERSION, n=1):
    entries = [typed("do the thing", T(0), version=version)]
    entries += [assistant("msg_%d" % i, model, us, T(0, 1), version=version) for i in range(n)]
    return entries


# ---------------------------------------------------------------- 1. prices

# 200 messages, each 10,000 tokens of every kind (5-minute cache writes). Per million tokens:
# fable 8+10+0.2+40 = 58.2 -> 0.582 per message; opus 29.2; sonnet 14.6; haiku 0.735 (prompt 30,000, short).
@pytest.mark.parametrize("model,short_name,expected", [
    (FABLE, "fable-5-2", "116.40"),
    (OPUS, "opus-5-5", "58.40"),
    (SONNET, "sonnet-5-5", "29.20"),
    (HAIKU, "haiku-5-5", "1.47"),
])
def test_price_of_each_model(tmp_path, model, short_name, expected):
    cfg = make_session(tmp_path, simple(model, usage(10000, 10000, 10000, 10000), n=200))
    out = run_ok(cfg)
    total = sections(out)[1]
    assert row(total, "session", short_name) == ["session", short_name, "-", "8,000,000", expected, expected, "0.00"]


# ---------------------------------------------------------------- 2. cache write durations

@pytest.mark.parametrize("cache_write,one_hour,expected", [
    (1000000, 0, "10.00"),         # all 5-minute: 1M * $10
    (1000000, 1000000, "16.00"),   # all 1-hour:   1M * $16
    (1000000, 400000, "12.40"),    # 600k * 10 + 400k * 16 = 6.0 + 6.4
])
def test_one_hour_and_five_minute_cache_writes_priced_differently(tmp_path, cache_write, one_hour, expected):
    cfg = make_session(tmp_path, simple(FABLE, usage(cc=cache_write, h1=one_hour)))
    total = sections(run_ok(cfg))[1]
    assert row(total, "session", "fable-5-2")[4] == expected


# ---------------------------------------------------------------- 3. haiku long prompts

# 100 messages each. Long prices 0.50 / 0.625 / 1.0 / 0.05 / 2.50, short 0.10 / 0.125 / 0.20 / 0.01 / 0.50.
@pytest.mark.parametrize("us,expected", [
    # prompt 60,000+30,000+20,000 = 110,000 > 100,000: (30000 + 12500 + 1500 + 25000) / 1e6 = 0.069 each
    (usage(inp=60000, cc=20000, cr=30000, out=10000), "6.90"),
    # same shape just under the limit (prompt 90,000): (4000 + 1250 + 150... ) short prices
    # in 40000*0.1=4000, cc 40000*0.125=5000, cr 10000*0.01=100, out 10000*0.5=5000 -> 0.0141 each
    (usage(inp=40000, cc=40000, cr=10000, out=10000), "1.41"),
    # exactly 100,000 is not over the limit: 100000 * 0.10 / 1e6 = 0.01 each
    (usage(inp=100000), "1.00"),
    # 100,001 is over: 100001 * 0.50 / 1e6 = 0.0500005 each
    (usage(inp=100001), "5.00"),
    # 1-hour cache writes count towards the prompt: 100,001 * 1.0 / 1e6 = 0.100001 each
    (usage(cc=100001, h1=100001), "10.00"),
    # cache reads count towards the prompt: 100,001 * 0.05 / 1e6 = 0.00500005 each
    (usage(cr=100001), "0.50"),
])
def test_haiku_prompt_over_100k_uses_higher_prices(tmp_path, us, expected):
    cfg = make_session(tmp_path, simple(HAIKU, us, n=100))
    total = sections(run_ok(cfg))[1]
    assert row(total, "session", "haiku-5-5")[4] == expected


def test_long_prompt_surcharge_applies_only_to_haiku(tmp_path):
    # fable, prompt 200,000 input: 200000 * 8 / 1e6 = 1.60 (no surcharge)
    cfg = make_session(tmp_path, simple(FABLE, usage(inp=200000)))
    assert row(sections(run_ok(cfg))[1], "session", "fable-5-2")[4] == "1.60"


# ---------------------------------------------------------------- 4. repeated message ids

def test_message_id_repeated_on_several_lines_is_counted_once(tmp_path):
    us = usage(inp=1000000)
    entries = [typed("go", T(0)),
               assistant("msg_1", FABLE, us, T(0, 1)),
               assistant("msg_1", FABLE, us, T(0, 2)),
               assistant("msg_1", FABLE, us, T(0, 3), tool_ids=["toolu_1"])]
    sub = [assistant("msg_a", SONNET, usage(inp=1000000), T(1)),
           assistant("msg_a", SONNET, usage(inp=1000000), T(1, 1))]
    cfg = make_session(tmp_path, entries, [agent("x", sub)])
    out = run_ok(cfg)
    last, total = sections(out)
    for part in (last, total):
        assert row(part, "session", "fable-5-2")[3:5] == ["1,000,000", "8.00"]
        assert row(part, "delegated", "sonnet-5-5")[2:5] == ["1", "1,000,000", "2.00"]


# ---------------------------------------------------------------- 5. unpriced model

def test_unknown_model_is_not_priced_and_noted(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"])]
    sub = [assistant("msg_a", "claude-unknown-9", usage(inp=1000, out=1000), T(1))]
    cfg = make_session(tmp_path, entries, [agent("x", sub)])
    out = run_ok(cfg)
    total = sections(out)[1]
    assert row(total, "delegated", "unknown-9") == ["delegated", "unknown-9", "1", "2,000", "not priced", "-", "-"]
    assert "1 message(s) ran on a model that is not in the price table and are not priced." in out


def test_all_priced_models_print_no_unpriced_note(tmp_path):
    cfg = make_session(tmp_path, simple(FABLE, usage(inp=1000)))
    assert "not priced" not in run_ok(cfg)


# ---------------------------------------------------------------- 6. at ceiling and price gap

def test_subagent_on_sonnet_in_fable_session_shows_cost_ceiling_and_price_gap(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"])]
    # 1M input + 1M output: sonnet 2 + 10 = 12.00; fable 8 + 40 = 48.00; gap 36.00
    sub = [assistant("msg_a", SONNET, usage(inp=1000000, out=1000000), T(1))]
    cfg = make_session(tmp_path, entries, [agent("x", sub)])
    last, total = sections(run_ok(cfg))
    for part in (last, total):
        assert row(part, "delegated", "sonnet-5-5") == ["delegated", "sonnet-5-5", "1", "2,000,000",
                                                          "12.00", "48.00", "36.00"]
        assert row(part, "delegated", "total") == ["delegated", "total", "1", "2,000,000",
                                                     "12.00", "48.00", "36.00"]
        assert row(part, "session", "fable-5-2")[6] == "0.00"


# ---------------------------------------------------------------- 7. session choice

def two_sessions(tmp_path):
    cfg = make_session(tmp_path, simple(FABLE, usage(inp=1000000)), sid=SID)               # 8.00
    make_session(tmp_path, simple(FABLE, usage(inp=2000000)), sid=OTHER_SID)               # 16.00
    proj = cfg / "projects" / "proj-a"
    os.utime(proj / (SID + ".jsonl"), (1000000000, 1000000000))
    os.utime(proj / (OTHER_SID + ".jsonl"), (2000000000, 2000000000))   # the other one is newer
    return cfg


def test_session_from_env_id(tmp_path):
    out = run_ok(two_sessions(tmp_path), env_session=SID)
    assert "session: %s (chosen by: this session's id)" % SID in out
    assert row(sections(out)[1], "session", "fable-5-2")[4] == "8.00"


def test_session_from_argument_without_env(tmp_path):
    out = run_ok(two_sessions(tmp_path), ["--session", OTHER_SID], env_session=None)
    assert "session: %s" % OTHER_SID in out
    assert row(sections(out)[1], "session", "fable-5-2")[4] == "16.00"


def test_session_argument_wins_over_env_id(tmp_path):
    out = run_ok(two_sessions(tmp_path), ["--session", OTHER_SID], env_session=SID)
    assert "session: %s" % OTHER_SID in out


def test_unfilled_placeholder_argument_keeps_env_id(tmp_path):
    out = run_ok(two_sessions(tmp_path), ["--session", "${CLAUDE_SESSION_ID}"], env_session=SID)
    assert "session: %s" % SID in out
    assert row(sections(out)[1], "session", "fable-5-2")[4] == "8.00"


def test_no_session_id_from_either_source_fails(tmp_path):
    proc = run(two_sessions(tmp_path), [], env_session=None)
    assert proc.returncode != 0
    assert "could not tell which session" in proc.stderr + proc.stdout


def test_unknown_session_id_fails(tmp_path):
    proc = run(two_sessions(tmp_path), ["--session", "99999999-9999-9999-9999-999999999999"], env_session=None)
    assert proc.returncode != 0
    assert "no transcript found" in proc.stderr + proc.stdout


def test_unknown_env_session_id_fails(tmp_path):
    proc = run(two_sessions(tmp_path), [], env_session="99999999-9999-9999-9999-999999999999")
    assert proc.returncode != 0


@pytest.mark.parametrize("args,env_session", [
    ([], None),
    (["--session", "${CLAUDE_SESSION_ID}"], None),
    ([], "${CLAUDE_CODE_SESSION_ID}"),     # an unusable env value is the same as none
    ([], ""),
])
def test_no_usable_id_never_reports_another_newer_session(tmp_path, args, env_session):
    cfg = make_session(tmp_path, simple(FABLE, usage(inp=1000000)), sid=OTHER_SID)   # only a newer other session
    proc = run(cfg, args, env_session)
    assert proc.returncode != 0
    assert "could not tell which session" in proc.stderr + proc.stdout
    assert OTHER_SID not in proc.stdout
    assert "LAST PROMPT" not in proc.stdout


# ---------------------------------------------------------------- 8. last prompt

def test_report_command_prompt_is_skipped_for_last_prompt(tmp_path):
    entries = [typed("first prompt", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000000), T(0, 1)),
               typed("second typed prompt", T(1)),
               assistant("msg_2", FABLE, usage(inp=2000000), T(1, 1)),
               typed(REPORT_CMD, T(2)),
               assistant("msg_3", FABLE, usage(inp=4000000), T(2, 1))]
    out = run_ok(make_session(tmp_path, entries))
    assert 'LAST PROMPT: "second typed prompt"' in out
    assert "/ecotier:report" not in out.split("SESSION TOTAL")[0]
    last, total = sections(out)
    assert row(last, "session", "fable-5-2")[3:5] == ["2,000,000", "16.00"]
    assert "2 prompt(s)" in total


def test_usage_after_report_command_is_in_total_but_not_last_prompt(tmp_path):
    entries = [typed("real work", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000000), T(0, 1)),
               typed(REPORT_CMD, T(2)),
               assistant("msg_2", FABLE, usage(inp=4000000), T(2, 1))]
    last, total = sections(run_ok(make_session(tmp_path, entries)))
    assert row(last, "session", "fable-5-2")[3:5] == ["1,000,000", "8.00"]
    assert row(total, "session", "fable-5-2")[3:5] == ["5,000,000", "40.00"]


def test_message_mentioning_report_command_is_still_a_normal_prompt(tmp_path):
    entries = [typed("earlier", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000000), T(0, 1)),
               typed("what does /ecotier:report do exactly?", T(1)),
               assistant("msg_2", FABLE, usage(inp=2000000), T(1, 1))]
    out = run_ok(make_session(tmp_path, entries))
    assert 'LAST PROMPT: "what does /ecotier:report do exactly?"' in out
    assert row(sections(out)[0], "session", "fable-5-2")[3] == "2,000,000"
    assert "2 prompt(s)" in sections(out)[1]


def test_peer_messages_and_tool_results_do_not_start_a_prompt(tmp_path):
    entries = [typed("the prompt", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000000), T(0, 1), tool_ids=["toolu_1"]),
               tool_result(T(0, 2)),
               typed("hello from a subagent", T(0, 3), origin="peer"),
               assistant("msg_2", FABLE, usage(inp=2000000), T(0, 4))]
    out = run_ok(make_session(tmp_path, entries))
    last, total = sections(out)
    assert 'LAST PROMPT: "the prompt"' in last
    assert row(last, "session", "fable-5-2")[3:5] == ["3,000,000", "24.00"]
    assert "1 prompt(s)" in total


def test_subagent_counted_under_prompt_that_started_it_not_by_its_timestamps(tmp_path):
    entries = [typed("prompt one", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"]),
               typed("prompt two", T(5)),
               assistant("msg_2", FABLE, usage(inp=1000), T(5, 1), tool_ids=["toolu_2"])]
    # both subagents ran after prompt two was sent
    sub_a = [assistant("msg_a", SONNET, usage(inp=1000), T(10))]
    sub_b = [assistant("msg_b", HAIKU, usage(inp=1000), T(10, 30))]
    cfg = make_session(tmp_path, entries, [agent("a", sub_a, "from prompt one", "toolu_1"),
                                           agent("b", sub_b, "from prompt two", "toolu_2")])
    out = run_ok(cfg)
    last, total = sections(out)
    assert 'LAST PROMPT: "prompt two"' in last
    assert "subagents started: 1" in last
    assert row(last, "delegated", "haiku-5-5")[2] == "1"
    assert "sonnet-5-5" not in last
    assert row(total, "delegated", "sonnet-5-5")[2] == "1"
    assert row(total, "delegated", "haiku-5-5")[2] == "1"
    assert "2 subagent(s)" in total


def test_subagent_of_earlier_last_prompt_is_counted_when_that_prompt_is_last(tmp_path):
    entries = [typed("prompt one", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"]),
               typed(REPORT_CMD, T(5))]
    sub_a = [assistant("msg_a", SONNET, usage(inp=1000), T(10))]
    out = run_ok(make_session(tmp_path, entries, [agent("a", sub_a, "d", "toolu_1")]))
    last = sections(out)[0]
    assert 'LAST PROMPT: "prompt one"' in last
    assert "subagents started: 1" in last
    assert row(last, "delegated", "sonnet-5-5")[2] == "1"


# ---------------------------------------------------------------- 9. transcript without origin

def test_transcript_without_origin_still_finds_prompts_and_warns(tmp_path):
    entries = [typed("<system-reminder>injected text</system-reminder>", T(0), origin=None),
               typed("hello there", T(0, 1), origin=None),
               assistant("msg_1", FABLE, usage(inp=1000000), T(0, 2)),
               tool_result(T(0, 3)),
               assistant("msg_2", FABLE, usage(inp=1000000), T(0, 4))]
    out = run_ok(make_session(tmp_path, entries))
    assert 'LAST PROMPT: "hello there"' in out
    assert "does not label which turns you typed" in out
    assert "1 prompt(s)" in sections(out)[1]
    assert row(sections(out)[0], "session", "fable-5-2")[3] == "2,000,000"


def test_labelled_transcript_has_no_missing_label_warning(tmp_path):
    out = run_ok(make_session(tmp_path, simple(FABLE, usage(inp=1000))))
    assert "does not label which turns you typed" not in out


# ---------------------------------------------------------------- 10. unlinked subagents

def test_subagent_without_meta_file_gives_could_not_be_linked_note(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1))]
    sub = [assistant("msg_a", SONNET, usage(inp=1000), T(1))]
    out = run_ok(make_session(tmp_path, entries, [agent("x", sub, meta=False)]))
    assert "1 subagent(s) could not be linked to the prompt that started them" in out
    assert row(sections(out)[1], "delegated", "sonnet-5-5")[2] == "1"


def test_unlinked_subagent_is_placed_by_start_time(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1))]
    sub = [assistant("msg_a", SONNET, usage(inp=1000), T(1))]
    last = sections(run_ok(make_session(tmp_path, entries, [agent("x", sub, meta=False)])))[0]
    assert "subagents started: 1" in last


def test_linked_subagent_has_no_could_not_be_linked_note(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"])]
    sub = [assistant("msg_a", SONNET, usage(inp=1000), T(1))]
    out = run_ok(make_session(tmp_path, entries, [agent("x", sub)]))
    assert "could not be linked" not in out


# ---------------------------------------------------------------- 11. version note

def test_version_note_when_version_differs(tmp_path):
    out = run_ok(make_session(tmp_path, simple(FABLE, usage(inp=1000), version="2.1.331")))
    assert "tested with Claude Code 2.1.332" in out
    assert "this session was written by 2.1.331" in out


def test_no_version_note_for_tested_version(tmp_path):
    out = run_ok(make_session(tmp_path, simple(FABLE, usage(inp=1000), version="2.1.332")))
    assert "tested with Claude Code" not in out
    assert "was written by" not in out


def test_version_note_when_two_versions_are_mixed(tmp_path):
    entries = simple(FABLE, usage(inp=1000)) + [assistant("msg_z", FABLE, usage(inp=1), T(1), version="2.1.400")]
    out = run_ok(make_session(tmp_path, entries))
    assert "this session was written by 2.1.332, 2.1.400" in out


# ---------------------------------------------------------------- 12. startup note

def test_startup_note_reports_average_smallest_largest_and_total(tmp_path):
    entries = [typed("go", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1", "toolu_2"])]
    # first requests: 10+1000+5000 = 6,010 (its 200 output tokens do not count) and 20+2000+8000 = 10,020
    sub_1 = [assistant("a1", FABLE, usage(10, 1000, 5000, 200), T(1)),
             assistant("a2", FABLE, usage(10, 1000, 900000, 5000), T(2))]       # later requests are ignored
    sub_2 = [assistant("b1", FABLE, usage(20, 2000, 8000, 300), T(1, 30))]
    cfg = make_session(tmp_path, entries, [agent("1", sub_1, "one", "toolu_1"), agent("2", sub_2, "two", "toolu_2")])
    out = run_ok(cfg)
    assert "that was 8,015 tokens per subagent on average" in out
    assert "(smallest 6,010, largest 10,020): 16,030 tokens and $0.03 in total" in out


def test_no_startup_note_without_subagents(tmp_path):
    out = run_ok(make_session(tmp_path, simple(FABLE, usage(inp=1000))))
    assert "per subagent on average" not in out


# ---------------------------------------------------------------- 13. --agents

def test_agents_flag_lists_each_subagent_description(tmp_path):
    entries = [typed("go", T(0)),
               assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1", "toolu_2"])]
    sub_1 = [assistant("a1", SONNET, usage(inp=1000000, out=1000000), T(1))]
    sub_2 = [assistant("b1", HAIKU, usage(inp=1000), T(1, 30))]
    cfg = make_session(tmp_path, entries, [agent("1", sub_1, "Audit the widget code", "toolu_1"),
                                           agent("2", sub_2, "Fix a typo", "toolu_2")])
    with_flag = run_ok(cfg, ["--agents"])
    without = run_ok(cfg)
    for text in ("Audit the widget code", "Fix a typo"):
        assert text in with_flag
        assert text not in without
    line = [l for l in with_flag.splitlines() if "Audit the widget code" in l][0]
    assert "sonnet-5-5" in line and "2,000,000 tok" in line and "$12.000 (at ceiling $48.000)" in line
    # listed under both tables
    assert with_flag.count("Audit the widget code") == 2


# ---------------------------------------------------------------- 14. nothing delegated

def test_session_without_subagents_says_nothing_was_delegated(tmp_path):
    out = run_ok(make_session(tmp_path, simple(FABLE, usage(inp=1000))))
    last, total = sections(out)
    for part in (last, total):
        assert row(part, "delegated", "nothing") == ["delegated", "nothing", "0", "0", "0.00", "0.00", "0.00"]
    assert "Nothing was delegated in this session" in out


def test_session_with_subagents_does_not_say_nothing_was_delegated(tmp_path):
    entries = [typed("go", T(0)), assistant("msg_1", FABLE, usage(inp=1000), T(0, 1), tool_ids=["toolu_1"])]
    sub = [assistant("a1", SONNET, usage(inp=1000), T(1))]
    out = run_ok(make_session(tmp_path, entries, [agent("x", sub)]))
    assert "Nothing was delegated" not in out


# ---------------------------------------------------------------- 15. mythos

def test_mythos_session_model_is_priced_like_fable(tmp_path):
    entries = [typed("go", T(0)),
               assistant("msg_1", "claude-mythos-5-2", usage(inp=1000000, out=1000000), T(0, 1),
                         tool_ids=["toolu_1"])]
    sub = [assistant("a1", SONNET, usage(inp=1000000, out=1000000), T(1))]
    out = run_ok(make_session(tmp_path, entries, [agent("x", sub)]))
    assert "session model (the ceiling): mythos-5-2" in out
    total = sections(out)[1]
    # 8 + 40 = 48.00 like fable
    assert row(total, "session", "mythos-5-2") == ["session", "mythos-5-2", "-", "2,000,000", "48.00", "48.00", "0.00"]
    # a sonnet subagent is compared against the mythos (fable) price
    assert row(total, "delegated", "sonnet-5-5")[4:7] == ["12.00", "48.00", "36.00"]
    assert "not in the price table" not in out
