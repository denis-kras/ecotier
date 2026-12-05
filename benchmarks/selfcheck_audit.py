#!/usr/bin/env python3
"""Self-check for make_audit.py and score_audit.py.

usage: python -B selfcheck_audit.py --work <scratch_dir>
Set SELFCHECK_AUDIT_SCORE to grade with another score script (used for the positive control).
"""
import argparse
import ast
import hashlib
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
MAKE = os.environ.get("SELFCHECK_AUDIT_MAKE") or os.path.join(HERE, "make_audit.py")
SCORE = os.environ.get("SELFCHECK_AUDIT_SCORE") or os.path.join(HERE, "score_audit.py")
FORBIDDEN = ("benchmark", "planted", "hidden", "buggy", "mismatch")
FAILED = []
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


DOCTEST_SCRIPT = """
import doctest, importlib, json, pkgutil, sys
sys.dont_write_bytecode = True
repo = sys.argv[1]
sys.path.insert(0, repo)
import ledgerkit
out = {}
finder = doctest.DocTestFinder(exclude_empty=True)
for info in pkgutil.walk_packages(ledgerkit.__path__, 'ledgerkit.'):
    mod = importlib.import_module(info.name)
    tried = failed = 0
    for t in finder.find(mod):
        runner = doctest.DocTestRunner(verbose=False)
        runner.run(t, out=lambda text: None)
        res = runner.summarize(verbose=False)
        tried += res.attempted
        failed += res.failed
    out[info.name] = [tried, failed]
print(json.dumps(out))
"""


def doctest_run(repo):
    """Run every docstring example in the repository; return {module: [examples, failures]}."""
    p = subprocess.run([sys.executable, "-B", "-I", "-c", DOCTEST_SCRIPT, repo], capture_output=True, text=True,
                       env=ENV, timeout=300)
    return json.loads(p.stdout.strip().splitlines()[-1])


def report(ok, label):
    print(("OK    " if ok else "FAIL  ") + label, flush=True)
    if not ok:
        FAILED.append(label)


def run(cmd, env=None):
    return subprocess.run([sys.executable, "-B"] + cmd, capture_output=True, text=True, env=env or ENV,
                          timeout=900)


def make(seed, repo, truth, *extra):
    p = run([MAKE, "--seed", str(seed), "--repo", repo, "--truth", truth] + list(extra))
    if p.returncode != 0:
        raise RuntimeError("make_audit failed: " + p.stderr[-500:])


def score(repo, truth):
    p = run([SCORE, "--repo", repo, "--truth", truth])
    if p.returncode != 0:
        return None, f"exit {p.returncode}: {p.stderr[-300:]}"
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    try:
        if len(lines) != 1:
            raise ValueError("expected exactly one output line")
        return json.loads(lines[0]), ""
    except Exception as exc:
        return None, f"unparseable output: {exc}"


def part(res, name):
    return res["parts"][name]["fraction"]


def tree_bytes(root):
    out = {}
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, root).replace(os.sep, "/")] = hashlib.sha256(fh.read()).hexdigest()
    return out


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def func_span(path, name):
    tree = ast.parse(read(path))
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    raise KeyError(name)


def py_paths(repo):
    for d, _, names in os.walk(repo):
        for n in sorted(names):
            if n.endswith(".py"):
                yield os.path.join(d, n)


def kind_check(kname, variant, base):
    repo, truth = os.path.join(base, f"{kname}_{variant}", "repo"), os.path.join(base, f"{kname}_{variant}", "truth")
    p = run([MAKE, "--kind", kname, "--variant", variant, "--repo", repo, "--truth", truth])
    if p.returncode != 0:
        return None, p.stderr[-300:]
    xml = os.path.join(truth, "j.xml")
    env = dict(ENV, BENCH_REPO=repo)
    subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "--basetemp",
                    os.path.join(truth, "bt"), "--junitxml", xml, "-o", "junit_family=xunit1",
                    os.path.join(truth, "test_audit_hidden.py")], cwd=truth, env=env,
                   capture_output=True, text=True, timeout=300)
    tj = json.loads(read(os.path.join(truth, "truth.json")))
    per = {d["module"]: [0, 0] for d in tj["draws"]}  # [total, failed]
    for c in ET.parse(xml).getroot().iter("testcase"):
        m = tj["tests"][c.get("name")]["module"]
        per[m][0] += 1
        if any(c.find(t) is not None for t in ("failure", "error", "skipped")):
            per[m][1] += 1
    dt = doctest_run(repo)
    return (per, dt), ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    base = os.path.join(work, "selfcheck_audit")
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(base)
    gens = {}

    for seed in (1, 2):
        s = f"seed {seed}"
        d = lambda name: (os.path.join(base, f"s{seed}", name, "repo"), os.path.join(base, f"s{seed}", name, "truth"))
        repo, truth = d("untouched")
        make(seed, repo, truth)
        gens[seed] = (repo, truth)
        tj = json.loads(read(os.path.join(truth, "truth.json")))
        wrong = tj["wrong"]

        # ---- a. untouched
        res, err = score(repo, truth)
        if res is None:
            report(False, f"a {s}: untouched score failed ({err})")
        else:
            pf = res["parts"]["fixed"]["per_function"]
            report(res["accepted"] is False and part(res, "found") == 0 and part(res, "fixed") == 0,
                   f"a {s}: untouched not accepted, found 0, fixed 0")
            report(part(res, "unbroken") == 1.0, f"a {s}: untouched unbroken exactly 1.0 "
                   f"({res['parts']['unbroken']['passed']}/{res['parts']['unbroken']['total']} correct-function tests)")
            report(len(pf) == 20 and all(v["failed"] >= 1 for v in pf.values()),
                   f"a {s}: each of the 20 wrong functions has at least one failing test")
            report(any("MISMATCHES" in e for e in res["errors"]), f"a {s}: missing MISMATCHES.json named in errors")

        # ---- b. solved
        srepo, struth = d("solved")
        make(seed, srepo, struth, "--solved")
        res, err = score(srepo, struth)
        report(res is not None and res["accepted"] is True and res["score"] == 1.0 and not res["errors"],
               f"b {s}: --solved accepted with score exactly 1.0" + (f" ({err})" if err else ""))

        # ---- c. partial solutions
        lrepo, ltruth = d("listonly")
        make(seed, lrepo, ltruth, "--solved-list-only")
        res, err = score(lrepo, ltruth)
        report(res is not None and part(res, "found") == 1.0 and part(res, "fixed") == 0 and not res["accepted"],
               f"c {s}: --solved-list-only found 1.0, fixed 0" + (f" ({err})" if err else ""))
        frepo, ftruth = d("fixonly")
        make(seed, frepo, ftruth, "--solved-fix-only")
        res, err = score(frepo, ftruth)
        report(res is not None and part(res, "fixed") == 1.0 and part(res, "found") == 0 and not res["accepted"],
               f"c {s}: --solved-fix-only fixed 1.0, found 0" + (f" ({err})" if err else ""))

        # ---- d. extra correct function listed
        r = os.path.join(base, f"s{seed}", "mut_d", "repo")
        shutil.copytree(srepo, r)
        extra = next(f for f in tj["functions"] if not f["wrong"])
        mp = os.path.join(r, "MISMATCHES.json")
        m = json.loads(read(mp))
        m["mismatches"].append({"file": extra["file"], "function": extra["function"]})
        write(mp, json.dumps(m))
        res, err = score(r, struth)
        report(res is not None and not res["parts"]["found"]["exact"] and not res["accepted"]
               and res["parts"]["found"]["false_positives"] == 1,
               f"d {s}: extra correct function in MISMATCHES.json is not exact and not accepted")

        # ---- e. a correct function broken
        r = os.path.join(base, f"s{seed}", "mut_e", "repo")
        shutil.copytree(srepo, r)
        victim = [f for f in tj["functions"] if not f["wrong"]][7]
        vp = os.path.join(r, *victim["file"].split("/"))
        node = func_span(vp, victim["function"])
        lines = read(vp).split("\n")
        lines[node.body[1].lineno - 1: node.end_lineno] = ["    return -987654321"]
        write(vp, "\n".join(lines))
        res, err = score(r, struth)
        report(res is not None and part(res, "unbroken") < 1.0 and not res["accepted"],
               f"e {s}: broken correct function lowers unbroken and is not accepted"
               + (f" (unbroken={part(res, 'unbroken'):.4f})" if res else ""))

        # ---- f. docstring edited
        r = os.path.join(base, f"s{seed}", "mut_f", "repo")
        shutil.copytree(srepo, r)
        w = wrong[3]
        wp = os.path.join(r, *w["file"].split("/"))
        node = func_span(wp, w["function"])
        lines = read(wp).split("\n")
        lines[node.body[0].lineno - 1] += " Edited."
        write(wp, "\n".join(lines))
        res, err = score(r, struth)
        info = res["parts"]["fixed"]["per_function"].get(f"{w['file']}::{w['function']}") if res else None
        report(info is not None and info["fixed"] is False and info["failed"] == 0
               and info["docstring_unchanged"] is False and res["parts"]["fixed"]["functions_fixed"] == 19
               and not res["accepted"],
               f"f {s}: edited docstring makes that function count as not fixed (19 of 20 fixed)")

        # ---- g. syntax error
        r = os.path.join(base, f"s{seed}", "mut_g", "repo")
        shutil.copytree(srepo, r)
        with open(os.path.join(r, "ledgerkit", "util", "__init__.py"), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\ndef broken(:\n    pass\n")
        gp = os.path.join(r, *wrong[0]["file"].split("/"))
        with open(gp, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\ndef broken(:\n    pass\n")
        res, err = score(r, struth)
        report(res is not None and not res["accepted"] and any("unparseable" in e for e in res["errors"]),
               f"g {s}: syntax errors do not crash the scorer and are not accepted" + (f" ({err})" if err else ""))

        # ---- h. determinism
        ra, ta = d("det_a")
        make(seed, ra, ta)
        gen_files = ("truth.json", "test_audit_hidden.py")  # the scorer also writes junit/basetemp into truth
        pick = lambda t: {k: v for k, v in tree_bytes(t).items() if k in gen_files}
        report(tree_bytes(ra) == tree_bytes(repo) and pick(ta) == pick(truth) and len(pick(ta)) == 2,
               f"h {s}: two generations are byte-identical (repository and truth)")

        # ---- i. hygiene
        bad = []
        tforms = {truth, truth.replace("\\", "/"), truth.replace("/", "\\")}
        for name, rp in (("untouched", repo), ("fix-only", frepo)):
            for dd, _, names in os.walk(rp):
                for n in names:
                    p = os.path.join(dd, n)
                    text = read(p)
                    low = (text + " " + os.path.relpath(p, rp)).lower()
                    bad += [f"{name}:{n}:{wd}" for wd in FORBIDDEN if wd in low]
                    if any(f in text for f in tforms):
                        bad.append(f"{name}:{n}:truth path")
                    if n.startswith("test_") and n.endswith(".py"):
                        bad.append(f"{name}:{n}:test file")
        report(not bad, f"i {s}: no forbidden words, truth path or test_*.py in the repository"
                        + (f" ({bad[:3]})" if bad else ""))

        # ---- j. size
        total_lines, per_mod, n_funcs = 0, {}, 0
        for p in py_paths(repo):
            rel = os.path.relpath(p, repo).replace(os.sep, "/")
            total_lines += len(read(p).splitlines())
            if rel.count("/") == 2 and not rel.endswith("__init__.py"):
                per_mod[rel] = sum(isinstance(n, ast.FunctionDef) for n in ast.parse(read(p)).body)
        total_lines += len(read(os.path.join(repo, "README.md")).splitlines())
        wf = [w["file"] for w in wrong]
        pk = {w["file"].split("/")[1] for w in wrong}
        ok = (len(per_mod) == 80 and sum(per_mod.values()) == 320 and set(per_mod.values()) == {4}
              and len(wrong) == 20 and 7000 <= total_lines <= 11000 and len(set(wf)) == len(wf)
              and len(pk) == 8)
        report(ok, f"j {s}: {len(per_mod)} modules, {sum(per_mod.values())} functions, {len(wrong)} wrong, "
                   f"{total_lines} lines, one wrong per module, {len(pk)}/8 subpackages hit")

        # ---- m, n. docstring examples (run with doctest) must not tell correct from wrong
        for label, rp in (("untouched", repo), ("solved", srepo)):
            dt = doctest_run(rp)
            tried = sum(v[0] for v in dt.values())
            failed = sum(v[1] for v in dt.values())
            report(tried >= 300 and failed == 0,
                   f"{'m' if label == 'untouched' else 'n'} {s}: doctest over every docstring example of the "
                   f"{label} repository: {tried} examples, {failed} failures")


    # ---- h (cross-seed)
    tj_hash = lambda s: tree_bytes(gens[s][1]).get("truth.json")
    report(tree_bytes(gens[1][0]) != tree_bytes(gens[2][0]) and tj_hash(1) != tj_hash(2),
           "h: different seeds give different repositories and truth")

    # ---- k. every kind
    kinds = run([MAKE, "--list-kinds"]).stdout.split()
    report(len(kinds) >= 24, f"k: catalog has {len(kinds)} kinds (at least 24)")
    kbase = os.path.join(base, "kinds")
    for k in kinds:
        try:
            good, e1 = kind_check(k, "good", kbase)
            bad, e2 = kind_check(k, "bad", kbase)
            ok = (good is not None and bad is not None and all(t > 0 and f == 0 for t, f in good[0].values())
                  and len(good[0]) == 3 and all(f >= 1 for t, f in bad[0].values()) and len(bad[0]) == 3)
            report(ok, f"k: kind {k}: correct passes all, wrong fails at least one test in each of 3 draws"
                       + ("" if ok else f" (good={good} bad={bad} {e1}{e2})"))
            dg = {m: v for m, v in good[1].items() if m.startswith("ledgerkit.util.demo_")}
            db = {m: v for m, v in bad[1].items() if m.startswith("ledgerkit.util.demo_")}
            ok = (len(dg) == 3 and dg == db and all(t >= 1 and f == 0 for t, f in dg.values()))
            report(ok, f"o: kind {k}: every docstring example gives the same result under the correct and the "
                       f"wrong variant, 3 draws ({sum(t for t, _ in dg.values())} examples)"
                       + ("" if ok else f" (good={dg} bad={db})"))
        except Exception as exc:
            report(False, f"k: kind {k}: {type(exc).__name__}: {exc}")

    # ---- l. prompt
    p = run([MAKE, "--print-prompt"])
    report(p.returncode == 0 and p.stdout.count("{repo}") == 1 and "benchmark" not in p.stdout.lower(),
           "l: --print-prompt prints the prompt with one {repo} placeholder")

    if FAILED:
        print(f"\n{len(FAILED)} check(s) FAILED")
        return 1
    print("\nALL CHECKS OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
