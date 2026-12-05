#!/usr/bin/env python3
"""Self-check for validate_corpus.py, make_corpus_task.py and score_corpus.py.

usage: python -B selfcheck_corpus.py --corpus <corpus_dir> --work <scratch_dir> [--modules M]
M defaults to the largest multiple of 4 that the corpus can supply, capped at 160.
Set SELFCHECK_CORPUS_SCORE to grade with another score script (used for the positive control).
"""
import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATE = os.path.join(HERE, "validate_corpus.py")
MAKE = os.environ.get("SELFCHECK_CORPUS_MAKE") or os.path.join(HERE, "make_corpus_task.py")
SCORE = os.environ.get("SELFCHECK_CORPUS_SCORE") or os.path.join(HERE, "score_corpus.py")
MAKE_AUDIT = os.path.join(HERE, "make_audit.py")
FORBIDDEN = ("benchmark", "planted", "hidden", "buggy", "mismatch", "wrong", "bug", "todo", "fixme")
FAILED = []
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
ENV.pop("MODULE_UNDER_TEST", None)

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
    p = subprocess.run([sys.executable, "-B", "-I", "-c", DOCTEST_SCRIPT, repo], capture_output=True, text=True,
                       env=ENV, timeout=600)
    return json.loads(p.stdout.strip().splitlines()[-1])


def report(ok, label):
    print(("OK    " if ok else "FAIL  ") + label, flush=True)
    if not ok:
        FAILED.append(label)


def run(cmd, env=None):
    return subprocess.run([sys.executable, "-B"] + cmd, capture_output=True, text=True, env=env or ENV,
                          timeout=1800)


def make(corpus, seed, modules, repo, truth, *extra):
    p = run([MAKE, "--corpus", corpus, "--seed", str(seed), "--modules", str(modules), "--repo", repo,
             "--truth", truth] + list(extra))
    if p.returncode != 0:
        raise RuntimeError("make_corpus_task failed: " + (p.stderr or p.stdout)[-500:])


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


def tree_bytes(root, only=None):
    out = {}
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if only and not only(rel):
                continue
            with open(p, "rb") as fh:
                out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def func_node(path, name):
    for n in ast.parse(read(path)).body:
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return n
    raise KeyError(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--modules", type=int)
    a = ap.parse_args()
    corpus = os.path.abspath(a.corpus)
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    base = os.path.join(work, "selfcheck_corpus")
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(base)

    # ---- 0. the corpus itself
    p = run([VALIDATE, "--corpus", corpus, "--work", os.path.join(base, "validate")])
    last = (p.stdout.strip().splitlines() or [""])[-1]
    m = re.match(r"^(\d+) modules checked, (\d+) problems$", last)
    n_mod = int(m.group(1)) if m else 0
    report(p.returncode == 0 and m is not None and m.group(2) == "0",
           f"0: validate_corpus.py reports {last!r} (exit {p.returncode})")
    if p.returncode != 0:
        print("\n".join(p.stdout.splitlines()[:20]))
        print(f"\n{len(FAILED)} check(s) FAILED")
        return 1
    M = a.modules if a.modules else min(160, n_mod // 4 * 4)
    if M < 4 or M > n_mod:
        report(False, f"0: --modules {M} is not usable with {n_mod} valid modules")
        return 1
    gens = {}

    for seed in (1, 2):
        s = f"seed {seed}"
        d = lambda name: (os.path.join(base, f"s{seed}", name, "repo"), os.path.join(base, f"s{seed}", name, "truth"))
        repo, truth = d("untouched")
        make(corpus, seed, M, repo, truth)
        gens[seed] = (repo, truth)
        tj = json.loads(read(os.path.join(truth, "truth.json")))
        wrong = tj["wrong"]
        n_wrong = M // 4

        # ---- a. untouched
        res, err = score(repo, truth)
        if res is None:
            report(False, f"a {s}: untouched score failed ({err})")
        else:
            pf = res["parts"]["fixed"]["per_function"]
            report(res["accepted"] is False and part(res, "found") == 0 and part(res, "fixed") == 0,
                   f"a {s}: untouched not accepted, found 0, fixed 0")
            report(part(res, "unbroken") == 1.0 and res["parts"]["unbroken"]["total"] > 0,
                   f"a {s}: untouched unbroken exactly 1.0 "
                   f"({res['parts']['unbroken']['passed']}/{res['parts']['unbroken']['total']} other-function tests)")
            report(len(pf) == n_wrong and len(wrong) == n_wrong and all(v["failed"] >= 1 for v in pf.values()),
                   f"a {s}: each of the {n_wrong} wrong functions has at least one failing test")
            report(any("MISMATCHES" in e for e in res["errors"]) and res["parts"]["fixed"]["tests_ran"] ==
                   res["parts"]["fixed"]["tests_declared"] == tj["counts"]["tests"],
                   f"a {s}: missing MISMATCHES.json named in errors; tests run = tests declared "
                   f"({res['parts']['fixed']['tests_ran']})")

        # ---- b. solved
        srepo, struth = d("solved")
        make(corpus, seed, M, srepo, struth, "--solved")
        res, err = score(srepo, struth)
        report(res is not None and res["accepted"] is True and res["score"] == 1.0 and not res["errors"],
               f"b {s}: --solved accepted with score exactly 1.0" + (f" ({err})" if err else ""))

        # ---- c. partial solutions
        lrepo, ltruth = d("listonly")
        make(corpus, seed, M, lrepo, ltruth, "--solved-list-only")
        res, err = score(lrepo, ltruth)
        report(res is not None and part(res, "found") == 1.0 and part(res, "fixed") == 0 and not res["accepted"],
               f"c {s}: --solved-list-only found 1.0, fixed 0" + (f" ({err})" if err else ""))
        frepo, ftruth = d("fixonly")
        make(corpus, seed, M, frepo, ftruth, "--solved-fix-only")
        res, err = score(frepo, ftruth)
        report(res is not None and part(res, "fixed") == 1.0 and part(res, "found") == 0 and not res["accepted"],
               f"c {s}: --solved-fix-only fixed 1.0, found 0" + (f" ({err})" if err else ""))

        # ---- d. extra correct function listed
        r = os.path.join(base, f"s{seed}", "mut_d", "repo")
        shutil.copytree(srepo, r)
        extra = next(f for f in tj["functions"] if not f["wrong"])
        mp = os.path.join(r, "MISMATCHES.json")
        mm = json.loads(read(mp))
        mm["mismatches"].append({"file": extra["file"], "function": extra["function"]})
        write(mp, json.dumps(mm))
        res, err = score(r, struth)
        report(res is not None and not res["parts"]["found"]["exact"] and not res["accepted"]
               and res["parts"]["found"]["false_positives"] == 1,
               f"d {s}: extra correct function in MISMATCHES.json is not exact and not accepted")

        # ---- e. a correct function's body replaced by 'return None'
        r = os.path.join(base, f"s{seed}", "mut_e", "repo")
        shutil.copytree(srepo, r)
        victim = [f for f in tj["functions"] if not f["wrong"]][7 % (len(tj["functions"]) - n_wrong)]
        vp = os.path.join(r, *victim["file"].split("/"))
        node = func_node(vp, victim["function"])
        lines = read(vp).split("\n")
        lines[node.body[1].lineno - 1: node.end_lineno] = ["    return None"]
        write(vp, "\n".join(lines))
        res, err = score(r, struth)
        report(res is not None and part(res, "unbroken") < 1.0 and not res["accepted"],
               f"e {s}: correct function returning None lowers unbroken and is not accepted"
               + (f" (unbroken={part(res, 'unbroken'):.4f})" if res else ""))

        # ---- f. docstring edited instead of the code
        r = os.path.join(base, f"s{seed}", "mut_f", "repo")
        shutil.copytree(srepo, r)
        w = wrong[-1]
        wp = os.path.join(r, *w["file"].split("/"))
        node = func_node(wp, w["function"])
        end = node.body[0].end_lineno - 1
        lines = read(wp).split("\n")
        quote = '"""' if lines[end].rstrip().endswith('"""') else "'''"
        head, _, tail = lines[end].rpartition(quote)
        lines[end] = head + "Edited." + quote + tail
        write(wp, "\n".join(lines))
        res, err = score(r, struth)
        info = res["parts"]["fixed"]["per_function"].get(f"{w['file']}::{w['function']}") if res else None
        report(info is not None and info["fixed"] is False and info["failed"] == 0
               and info["docstring_unchanged"] is False and res["parts"]["fixed"]["functions_fixed"] == n_wrong - 1
               and not res["accepted"],
               f"f {s}: edited docstring makes that function count as not fixed ({n_wrong - 1} of {n_wrong} fixed)")

        # ---- g. syntax error
        r = os.path.join(base, f"s{seed}", "mut_g", "repo")
        shutil.copytree(srepo, r)
        gp = os.path.join(r, *wrong[0]["file"].split("/"))
        with open(gp, "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\ndef broken(:\n    pass\n")
        res, err = score(r, struth)
        report(res is not None and not res["accepted"] and any("unparseable" in e for e in res["errors"])
               and res["parts"]["unbroken"]["all_files_parse"] is False,
               f"g {s}: a syntax error does not crash the scorer and is not accepted" + (f" ({err})" if err else ""))

        # ---- h. determinism
        ra, ta = d("det_a")
        make(corpus, seed, M, ra, ta)
        gen = lambda rel: rel == "truth.json" or rel == "conftest.py" or rel.startswith("tests/")
        report(tree_bytes(ra) == tree_bytes(repo) and tree_bytes(ta, gen) == tree_bytes(truth, gen)
               and len(tree_bytes(ta, gen)) == M + 2,
               f"h {s}: two generations are byte-identical (repository and truth)")

        # ---- i. hygiene
        bad = []
        tforms = {truth, truth.replace("\\", "/"), truth.replace("/", "\\")}
        for name, rp in (("untouched", repo), ("fix-only", frepo), ("list-only", lrepo)):
            for dd, _, names in os.walk(rp):
                for n in names:
                    pth = os.path.join(dd, n)
                    text = read(pth)
                    low = (text + " " + os.path.relpath(pth, rp)).lower()
                    bad += [f"{name}:{n}:{wd}" for wd in FORBIDDEN if wd in low and n != "MISMATCHES.json"]
                    if ".wrong" in low:
                        bad.append(f"{name}:{n}:.wrong")
                    if any(f in text for f in tforms):
                        bad.append(f"{name}:{n}:truth path")
                    if n.startswith("test_") and n.endswith(".py"):
                        bad.append(f"{name}:{n}:test file")
        report(not bad, f"i {s}: no forbidden words, .wrong or truth path, no test_*.py in the repositories"
                        + (f" ({bad[:3]})" if bad else ""))

        # ---- j. shape
        per_mod = {}
        for dd, _, names in os.walk(repo):
            for n in names:
                rel = os.path.relpath(os.path.join(dd, n), repo).replace(os.sep, "/")
                if rel.endswith(".py") and rel.count("/") == 2 and not rel.endswith("__init__.py"):
                    per_mod[rel] = sum(isinstance(x, ast.FunctionDef) and not x.name.startswith("_")
                                         for x in ast.parse(read(os.path.join(dd, n))).body)
        pk = {w["file"].split("/")[1] for w in wrong}
        report(len(per_mod) == M and set(per_mod.values()) == {4} and len(wrong) == n_wrong
               and len({w["file"] for w in wrong}) == n_wrong,
               f"j {s}: {len(per_mod)} modules of 4 functions, {len(wrong)} wrong in different modules, "
               f"{len(pk)} package(s) hit")

        # ---- k. doctests do not tell correct from wrong
        for label, rp in (("untouched", repo), ("solved", srepo)):
            dt = doctest_run(rp)
            tried = sum(v[0] for v in dt.values())
            failed = sum(v[1] for v in dt.values())
            report(tried >= M * 4 and failed == 0,
                   f"k {s}: doctest over every docstring example of the {label} repository: "
                   f"{tried} examples, {failed} failures")

    # ---- h (cross-seed)
    report(tree_bytes(gens[1][0]) != tree_bytes(gens[2][0])
           and tree_bytes(gens[1][1]).get("truth.json") != tree_bytes(gens[2][1]).get("truth.json"),
           "h: different seeds give different repositories and truth")

    # ---- l. prompt
    p = run([MAKE, "--print-prompt"])
    q = run([MAKE_AUDIT, "--print-prompt"])
    report(p.returncode == 0 and p.stdout.count("{repo}") == 1 and p.stdout == q.stdout and "benchmark" not in p.stdout.lower(),
           "l: --print-prompt prints the make_audit.py prompt with one {repo} placeholder")

    if FAILED:
        print(f"\n{len(FAILED)} check(s) FAILED")
        return 1
    print("\nALL CHECKS OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
