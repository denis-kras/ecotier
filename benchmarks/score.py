#!/usr/bin/env python3
"""Grade a task repository against ground truth.

usage: python score.py --repo <repo_dir> --truth <truth_dir>
Prints one JSON object and exits 0 even when the repository is broken.
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}
CONFIG_MODULE = "app.core.config"


def f1(tp, fp, fn):
    den = 2 * tp + fp + fn
    return 1.0 if den == 0 else 2.0 * tp / den


def read_json(path, errors, label):
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        errors.append(f"{label}: missing")
    except Exception as exc:  # unparseable
        errors.append(f"{label}: unparseable ({type(exc).__name__})")
    return None


def py_files(repo):
    out = []
    for root, dirs, names in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in sorted(names):
            if n.endswith(".py"):
                out.append(os.path.relpath(os.path.join(root, n), repo).replace(os.sep, "/"))
    return sorted(out)


def parse_all(repo, errors):
    trees, bad = {}, []
    for rel in py_files(repo):
        try:
            with open(os.path.join(repo, *rel.split("/")), "rb") as fh:
                trees[rel] = ast.parse(fh.read())
        except Exception:
            trees[rel] = None
            bad.append(rel)
            errors.append(f"unparseable python file: {rel}")
    return trees, bad


# ------------------------------------------------------------------------------------------- job 1
def score_bugs(repo, truth, truth_json, errors):
    res = {"passed": 0, "total": 0, "per_module": {}, "fraction": 0.0, "ok": False}
    try:
        declared = truth_json["tally"]["tests"]
        res["total"] = len(declared)
        test_file = os.path.join(truth, "test_tally_hidden.py")
        if not os.path.isfile(test_file):
            errors.append("bugs: hidden test file missing")
            return res
        xml_path = os.path.join(truth, "junit_result.xml")
        if os.path.exists(xml_path):
            os.remove(xml_path)
        cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q",
               "--basetemp", os.path.join(truth, "pt_basetemp"),
               "--junitxml", xml_path, "-o", "junit_family=xunit1", test_file]
        env = dict(os.environ)
        env["BENCH_REPO"] = repo
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            proc = subprocess.run(cmd, cwd=truth, env=env, capture_output=True, text=True, timeout=240)
        except subprocess.TimeoutExpired:
            errors.append("bugs: hidden tests timed out")
            return res
        if not os.path.isfile(xml_path):
            tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-1:] or [""]
            errors.append("bugs: pytest produced no result file: " + tail[0][:200])
            return res
        root = ET.parse(xml_path).getroot()
        cases = list(root.iter("testcase"))
        seen = {}
        for c in cases:
            bad = any(c.find(t) is not None for t in ("failure", "error", "skipped"))
            seen[c.get("name")] = not bad
        if len(cases) != len(seen) or set(seen) != set(declared):
            errors.append(f"bugs: ran {len(cases)} tests, truth declares {len(declared)}; names disagree")
            return res
        per = {m: {"passed": 0, "total": 0, "failed": 0} for m in truth_json["tally"]["modules"]}
        n_keep = 0
        for name, info in declared.items():
            m = per[info["module"]]
            m["total"] += 1
            if seen[name]:
                m["passed"] += 1
            else:
                m["failed"] += 1
            if info["kind"] == "keep":
                n_keep += 1
        passed = sum(1 for v in seen.values() if v)
        total = len(declared)
        res.update(passed=passed, total=total, per_module=per)
        if passed == total:
            res["fraction"] = 1.0
        else:
            denom = total - n_keep
            res["fraction"] = max(0.0, (passed - n_keep) / denom) if denom > 0 else 0.0
        res["ok"] = passed == total
    except Exception as exc:
        errors.append(f"bugs: {type(exc).__name__}: {exc}")
        res["fraction"] = 0.0
        res["ok"] = False
    return res


# ------------------------------------------------------------------------------------------- job 2
def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


class FileFacts:
    """What one parsed file binds from the config module and what it calls."""

    def __init__(self, tree):
        self.local_funcs = {}      # local name -> original name imported from the config module
        self.module_names = set()  # local names bound to the config module
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level == 0:
                if node.module == CONFIG_MODULE:
                    for al in node.names:
                        self.local_funcs[al.asname or al.name] = al.name
                elif node.module == "app.core":
                    for al in node.names:
                        if al.name == "config":
                            self.module_names.add(al.asname or "config")
            elif isinstance(node, ast.Import):
                for al in node.names:
                    if al.name == CONFIG_MODULE and al.asname:
                        self.module_names.add(al.asname)
        self.tree = tree

    def _is_config_module(self, node):
        d = dotted(node)
        return d is not None and (d in self.module_names or d == CONFIG_MODULE)

    def calls(self, func_name):
        for node in ast.walk(self.tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            if isinstance(f, ast.Name) and self.local_funcs.get(f.id) == func_name:
                return True
            if isinstance(f, ast.Attribute) and f.attr == func_name and self._is_config_module(f.value):
                return True
        return False

    def refers_old(self, old):
        if old in self.local_funcs.values():
            return True
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Attribute) and node.attr == old and self._is_config_module(node.value):
                return True
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == old:
                return True
        return False


def top_level_defs(tree):
    return {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


def panel_ok(tree):
    has_def = False
    has_call = False
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "Panel":
            has_def = any(isinstance(n, ast.FunctionDef) and n.name == "load_settings" for n in node.body)
            for sub in ast.walk(node):
                if (isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute)
                        and sub.func.attr == "load_settings"
                        and isinstance(sub.func.value, ast.Name) and sub.func.value.id == "self"):
                    has_call = True
    return has_def, has_call


def score_rename(trees, bad, truth_json, errors):
    checks = {}
    res = {"checks": checks, "fraction": 0.0, "ok": False}
    try:
        r = truth_json["rename"]
        old, new, cfg = r["old"], r["new"], r["config_file"]
        facts = {rel: FileFacts(t) for rel, t in trees.items() if t is not None}
        cfg_tree = trees.get(cfg)
        defs = top_level_defs(cfg_tree) if cfg_tree is not None else set()
        checks["new_defined_in_config"] = new in defs
        checks["old_definition_gone"] = cfg_tree is not None and old not in defs
        checks["no_old_name_references"] = (cfg_tree is not None and
                                            not any(f.refers_old(old) for f in facts.values()))
        universe = set(r["universe"])
        found = {rel for rel, f in facts.items() if rel != cfg and rel in universe and f.calls(new)}
        checks["new_name_callers_match_truth"] = found == set(r["callers"])
        v2_def = "load_settings_v2" in defs
        checks["lookalike_v2_defined"] = v2_def
        checks["lookalike_v2_calls_kept"] = all(
            rel in facts and facts[rel].calls("load_settings_v2") for rel in r["v2_callers"])
        checks["lookalike_reload_defined"] = "reload_settings" in defs
        checks["lookalike_reload_calls_kept"] = all(
            rel in facts and facts[rel].calls("reload_settings") for rel in r["reload_callers"])
        pt = trees.get(r["panel_file"])
        has_def, has_call = panel_ok(pt) if pt is not None else (False, False)
        checks["lookalike_panel_method_defined"] = has_def
        checks["lookalike_panel_call_kept"] = has_call
        checks["all_python_files_parse"] = not bad
        res["callers_found"] = sorted(found)
        vals = list(checks.values())
        res["ok"] = all(vals)
        attempted = checks["new_defined_in_config"] or bool(found)
        res["fraction"] = (sum(1 for v in vals if v) / len(vals)) if attempted else 0.0
        if not attempted:
            res["gated"] = True
    except Exception as exc:
        errors.append(f"rename: {type(exc).__name__}: {exc}")
        res["fraction"] = 0.0
        res["ok"] = False
    return res


# ------------------------------------------------------------------------------------------- job 3
def score_inventory(repo, truth_json, errors):
    res = {"true_positives": 0, "false_positives": 0, "misses": 0, "f1": 0.0, "exact": False,
           "fraction": 0.0, "ok": False}
    try:
        want = {(d["file"], d["flag"]) for d in truth_json["inventory"]["flags"]}
        path = os.path.join(repo, "INVENTORY.json")
        data = read_json(path, errors, "inventory: INVENTORY.json")
        if data is None:
            res["misses"] = len(want)
            return res
        items = data.get("flags") if isinstance(data, dict) else None
        if not isinstance(items, list):
            errors.append("inventory: INVENTORY.json has no 'flags' list")
            res["misses"] = len(want)
            return res
        got = set()
        for it in items:
            if isinstance(it, dict) and isinstance(it.get("file"), str) and isinstance(it.get("flag"), str):
                got.add((it["file"], it["flag"]))
            else:
                errors.append("inventory: malformed entry ignored")
        tp, fp, fn = len(got & want), len(got - want), len(want - got)
        score = f1(tp, fp, fn)
        res.update(true_positives=tp, false_positives=fp, misses=fn, f1=score, exact=(fp == 0 and fn == 0))
        res["fraction"] = 1.0 if res["exact"] else score
        res["ok"] = res["exact"]
    except Exception as exc:
        errors.append(f"inventory: {type(exc).__name__}: {exc}")
    return res


# ------------------------------------------------------------------------------------------- job 4
HEAD = re.compile(r"^## Q(\d+)\.\s*(.*?)\s*$")


def parse_faq(text):
    entries, order, cur = {}, [], None
    dup = False
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            n = int(m.group(1))
            if n in entries:
                dup = True
            cur = n
            entries[n] = [m.group(2), []]
            order.append(n)
        elif line.startswith("# ") or line.startswith("## "):
            cur = None
        elif cur is not None:
            entries[cur][1].append(line)
    out = {n: (h, "\n".join(b).strip()) for n, (h, b) in entries.items()}
    return out, order, dup


def score_duplicates(repo, truth_json, errors):
    res = {"wrongly_deleted": [], "not_deleted": [], "f1": 0.0, "exact": False, "kept_unchanged": False,
           "fraction": 0.0, "ok": False}
    try:
        d = truth_json["duplicates"]
        path = os.path.join(repo, "docs", "faq.md")
        if not os.path.isfile(path):
            errors.append("duplicates: docs/faq.md missing")
            res["not_deleted"] = list(d["delete"])
            return res
        with open(path, "r", encoding="utf-8-sig") as fh:
            text = fh.read()
        entries, order, dup = parse_faq(text)
        all_n, delete = set(d["all"]), set(d["delete"])
        present = set(entries) & all_n
        pred = all_n - present
        wrong = sorted(pred - delete)
        missed = sorted(delete - pred)
        tp = len(pred & delete)
        score = f1(tp, len(wrong), len(missed))
        unchanged = not dup and not (set(entries) - all_n)
        for n_str, want in d["keep"].items():
            n = int(n_str)
            if n in entries and entries[n] != (want["heading"], want["body"].strip()):
                unchanged = False
        exact = not wrong and not missed
        res.update(wrongly_deleted=wrong, not_deleted=missed, f1=score, exact=exact, kept_unchanged=unchanged)
        if exact and unchanged:
            res["fraction"] = 1.0
            res["ok"] = True
        else:
            res["fraction"] = score * (1.0 if unchanged else 0.5)
            if res["fraction"] >= 1.0:
                res["fraction"] = 0.5
    except Exception as exc:
        errors.append(f"duplicates: {type(exc).__name__}: {exc}")
    return res


# ------------------------------------------------------------------------------------------- main
def run(repo, truth):
    errors = []
    names = ["bugs", "rename", "inventory", "duplicates"]
    jobs = {n: {"fraction": 0.0, "ok": False} for n in names}
    truth_json = read_json(os.path.join(truth, "truth.json"), errors, "truth.json")
    if truth_json is not None and os.path.isdir(repo):
        trees, bad = parse_all(repo, errors)
        jobs["bugs"] = score_bugs(repo, truth, truth_json, errors)
        jobs["rename"] = score_rename(trees, bad, truth_json, errors)
        jobs["inventory"] = score_inventory(repo, truth_json, errors)
        jobs["duplicates"] = score_duplicates(repo, truth_json, errors)
    elif not os.path.isdir(repo):
        errors.append("repository folder missing")
    fractions = [float(jobs[n].get("fraction", 0.0)) for n in names]
    score = sum(fractions) / 4.0
    accepted = all(jobs[n].get("ok") is True for n in names)
    return {"jobs": jobs, "score": score, "accepted": accepted, "errors": errors}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--truth", required=True)
    a = ap.parse_args(argv)
    try:
        out = run(os.path.abspath(a.repo), os.path.abspath(a.truth))
    except Exception as exc:  # never raise
        out = {"jobs": {n: {"fraction": 0.0, "ok": False} for n in ("bugs", "rename", "inventory", "duplicates")},
               "score": 0.0, "accepted": False, "errors": [f"fatal: {type(exc).__name__}: {exc}"]}
    sys.stdout.write(json.dumps(out, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
