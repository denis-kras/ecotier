#!/usr/bin/env python3
"""Grade a corpus-task repository against ground truth.

usage: python score_corpus.py --repo <repo_dir> --truth <truth_dir>
Prints one JSON object (same shape as score_audit.py) and exits 0 even when the repository is broken.
"""
import argparse
import ast
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}


def f1(tp, fp, fn):
    den = 2 * tp + fp + fn
    return 1.0 if den == 0 else 2.0 * tp / den


def read_json(path, errors, label):
    try:
        with open(path, "r", encoding="utf-8-sig") as fh:
            return json.load(fh)
    except FileNotFoundError:
        errors.append(f"{label}: missing")
    except Exception as exc:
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


def norm_path(p):
    p = p.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p


# ------------------------------------------------------------------------------------------- found
def score_found(repo, tj, errors):
    res = {"true_positives": 0, "false_positives": 0, "misses": 0, "precision": 0.0, "recall": 0.0,
           "f1": 0.0, "exact": False, "fraction": 0.0}
    try:
        want = {(w["file"], w["function"]) for w in tj["wrong"]}
        res["misses"] = len(want)
        data = read_json(os.path.join(repo, "MISMATCHES.json"), errors, "MISMATCHES.json")
        if data is None:
            return res
        items = data.get("mismatches") if isinstance(data, dict) else None
        if not isinstance(items, list):
            errors.append("MISMATCHES.json: no 'mismatches' list")
            return res
        got = set()
        for it in items:
            if isinstance(it, dict) and isinstance(it.get("file"), str) and isinstance(it.get("function"), str):
                got.add((norm_path(it["file"]), it["function"].strip()))
            else:
                errors.append("MISMATCHES.json: malformed entry ignored")
        tp, fp, fn = len(got & want), len(got - want), len(want - got)
        score = f1(tp, fp, fn)
        res.update(true_positives=tp, false_positives=fp, misses=fn, f1=score,
                   precision=(tp / (tp + fp)) if tp + fp else 0.0,
                   recall=(tp / len(want)) if want else 0.0, exact=(fp == 0 and fn == 0 and bool(want)))
        res["fraction"] = score
    except Exception as exc:
        errors.append(f"found: {type(exc).__name__}: {exc}")
    return res


# ------------------------------------------------------------------------------------------- tests
def run_hidden_tests(repo, truth, tj, errors):
    """Return {test_key: passed} for every declared test, or None when the run is unusable."""
    declared = tj["tests"]
    tests_dir = os.path.join(truth, "tests")
    if not os.path.isdir(tests_dir):
        errors.append("tests: hidden test folder missing")
        return None
    xml_path = os.path.join(truth, "junit_result.xml")
    if os.path.exists(xml_path):
        os.remove(xml_path)
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q",
           "--basetemp", os.path.join(truth, "pt_basetemp"),
           "--junitxml", xml_path, "-o", "junit_family=xunit1", tests_dir]
    env = dict(os.environ)
    env["BENCH_REPO"] = repo
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.pop("MODULE_UNDER_TEST", None)
    env.pop("PYTHONPATH", None)
    try:
        proc = subprocess.run(cmd, cwd=truth, env=env, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        errors.append("tests: hidden tests timed out")
        return None
    if not os.path.isfile(xml_path):
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-1:] or [""]
        errors.append("tests: pytest produced no result file: " + tail[0][:200])
        return None
    cases = list(ET.parse(xml_path).getroot().iter("testcase"))
    seen = {}
    for c in cases:
        bad = any(c.find(t) is not None for t in ("failure", "error", "skipped"))
        key = (c.get("classname") or "").split(".")[-1] + "::" + (c.get("name") or "")
        seen[key] = seen.get(key, True) and not bad
    ran = {k: v for k, v in seen.items() if k in declared}
    stray = [k for k in seen if k not in declared and k.split("::")[0].startswith("test_")
             and k.split("::")[1].startswith("test_")]
    if stray:
        errors.append(f"tests: ran {len(cases)} test cases, truth declares {len(declared)}; "
                      f"{len(stray)} undeclared tests ran")
        return None
    if len(ran) != len(declared):
        missing = len(declared) - len(ran)
        errors.append(f"tests: ran {len(ran)} of the {len(declared)} declared tests; "
                      f"{missing} did not run and count as failed")
    return {k: ran.get(k, False) for k in declared}


def docstring_of(tree, name):
    if tree is None:
        return None
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return ast.get_docstring(n)
    return None


def score_fixed_unbroken(repo, truth, tj, trees, bad, errors):
    fixed = {"per_function": {}, "functions_fixed": 0, "total": 0, "tests_ran": 0, "tests_declared": 0,
             "fraction": 0.0}
    unb = {"passed": 0, "total": 0, "all_files_parse": not bad, "unparseable": list(bad),
           "fraction": 0.0}
    try:
        declared = tj["tests"]
        wrong = tj["wrong"]
        fixed["total"] = len(wrong)
        fixed["tests_declared"] = len(declared)
        seen = run_hidden_tests(repo, truth, tj, errors)
        if seen is None:
            return fixed, unb
        fixed["tests_ran"] = len(seen)
        by_func = {}
        for name, info in declared.items():
            by_func.setdefault((info["file"], info["function"]), []).append(name)
        n_fixed = 0
        for w in wrong:
            key = (w["file"], w["function"])
            names = by_func.get(key, [])
            failed = sum(1 for n in names if not seen[n])
            doc_ok = docstring_of(trees.get(w["file"]), w["function"]) == w["docstring"]
            ok = bool(names) and failed == 0 and doc_ok
            n_fixed += ok
            fixed["per_function"][f"{w['file']}::{w['function']}"] = {
                "fixed": ok, "tests": len(names), "failed": failed, "docstring_unchanged": doc_ok}
        fixed["functions_fixed"] = n_fixed
        fixed["fraction"] = n_fixed / len(wrong) if wrong else 0.0
        right = [n for n, info in declared.items() if not info["wrong"]]
        passed = sum(1 for n in right if seen[n])
        unb["passed"], unb["total"] = passed, len(right)
        frac = passed / len(right) if right else 0.0
        unb["fraction"] = frac if not bad else frac * 0.5
    except Exception as exc:
        errors.append(f"tests: {type(exc).__name__}: {exc}")
        fixed["fraction"] = 0.0
        unb["fraction"] = 0.0
    return fixed, unb


# ------------------------------------------------------------------------------------------- main
def run(repo, truth):
    errors = []
    found = {"fraction": 0.0, "exact": False}
    fixed = {"fraction": 0.0}
    unb = {"fraction": 0.0}
    tj = read_json(os.path.join(truth, "truth.json"), errors, "truth.json")
    if not os.path.isdir(repo):
        errors.append("repository folder missing")
    elif tj is not None:
        trees, bad = parse_all(repo, errors)
        found = score_found(repo, tj, errors)
        fixed, unb = score_fixed_unbroken(repo, truth, tj, trees, bad, errors)
    parts = {"found": found, "fixed": fixed, "unbroken": unb}
    fr = [float(parts[k].get("fraction", 0.0)) for k in ("found", "fixed", "unbroken")]
    score = sum(fr) / 3.0
    accepted = (found.get("exact") is True and fixed.get("fraction") == 1.0 and unb.get("fraction") == 1.0)
    return {"parts": parts, "score": score, "accepted": accepted, "errors": errors}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--truth", required=True)
    a = ap.parse_args(argv)
    try:
        out = run(os.path.abspath(a.repo), os.path.abspath(a.truth))
    except Exception as exc:  # never raise
        out = {"parts": {k: {"fraction": 0.0} for k in ("found", "fixed", "unbroken")},
               "score": 0.0, "accepted": False, "errors": [f"fatal: {type(exc).__name__}: {exc}"]}
    sys.stdout.write(json.dumps(out, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
