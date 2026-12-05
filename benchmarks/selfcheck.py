#!/usr/bin/env python3
"""Self-check for make_task.py and score.py.

usage: python -B selfcheck.py --work <scratch_dir>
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
MAKE = os.path.join(HERE, "make_task.py")
SCORE = os.environ.get("SELFCHECK_SCORE") or os.path.join(HERE, "score.py")
MODULES = ["pricing", "dates", "text", "intervals", "inventory", "rounding"]
JOBS = ["bugs", "rename", "inventory", "duplicates"]
FAILED = []
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")


def report(ok, label):
    print(("OK    " if ok else "FAIL  ") + label, flush=True)
    if not ok:
        FAILED.append(label)


def run(cmd):
    return subprocess.run([sys.executable, "-B"] + cmd, capture_output=True, text=True, env=ENV, timeout=600)


def make(seed, repo, truth, *extra):
    p = run([MAKE, "--seed", str(seed), "--repo", repo, "--truth", truth] + list(extra))
    if p.returncode != 0:
        raise RuntimeError("make_task failed: " + p.stderr[-500:])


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


def fr(res, job):
    return res["jobs"][job]["fraction"]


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


def py_paths(repo):
    for d, _, names in os.walk(repo):
        for n in sorted(names):
            if n.endswith(".py"):
                yield os.path.join(d, n)


def ast_flags(repo):
    got = set()
    for p in py_paths(repo):
        rel = os.path.relpath(p, repo).replace(os.sep, "/")
        tree = ast.parse(read(p))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "add_argument"):
                for arg in node.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str) and arg.value.startswith("--"):
                        got.add((rel, arg.value))
    return got


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    work = os.path.abspath(a.work)
    os.makedirs(work, exist_ok=True)
    base = os.path.join(work, "selfcheck")
    if os.path.isdir(base):
        shutil.rmtree(base)
    os.makedirs(base)

    for seed in (1, 2, 3):
        s = f"seed {seed}"
        d = lambda name: (os.path.join(base, f"s{seed}", name, "repo"), os.path.join(base, f"s{seed}", name, "truth"))
        # ---- a. untouched
        repo, truth = d("untouched")
        make(seed, repo, truth)
        res, err = score(repo, truth)
        if res is None:
            report(False, f"a {s}: untouched score failed ({err})")
        else:
            per = res["jobs"]["bugs"]["per_module"]
            weak = [m for m in MODULES if per.get(m, {}).get("failed", 0) < 2 or per.get(m, {}).get("total", 0) < 5]
            report(not res["accepted"], f"a {s}: untouched is not accepted")
            report(not weak, f"a {s}: every module has >=5 hidden tests and >=2 failing before the fix"
                             + (f" (weak: {weak})" if weak else ""))
            report(all(fr(res, j) < 1 for j in ("rename", "inventory", "duplicates")),
                   f"a {s}: untouched rename/inventory/duplicates fractions below 1")
            report(res["score"] < 0.5, f"a {s}: untouched score {res['score']:.3f} below 0.5")
            report(res["errors"] and any("INVENTORY" in e for e in res["errors"]),
                   f"a {s}: missing INVENTORY.json is named in errors")

        # ---- b. solved
        srepo, struth = d("solved")
        make(seed, srepo, struth, "--solved")
        res, err = score(srepo, struth)
        report(res is not None and res["accepted"] is True and res["score"] == 1.0 and not res["errors"],
               f"b {s}: solved accepted with score exactly 1.0" + (f" ({err})" if err else ""))

        # ---- c. solved except K
        for k in (1, 2, 3, 4):
            r2, t2 = d(f"except{k}")
            make(seed, r2, t2, "--solved-except", str(k))
            res, err = score(r2, t2)
            if res is None:
                report(False, f"c {s}: solved-except {k} score failed ({err})")
                continue
            others = [j for i, j in enumerate(JOBS, 1) if i != k]
            ok = (not res["accepted"] and fr(res, JOBS[k - 1]) < 1 and all(fr(res, j) == 1 for j in others))
            report(ok, f"c {s}: solved-except {k}: {JOBS[k - 1]} below 1, other three exactly 1 "
                       f"({JOBS[k - 1]}={fr(res, JOBS[k - 1]):.3f})")

        # ---- d. wrongly renamed lookalike
        r3 = os.path.join(base, f"s{seed}", "mut_d", "repo")
        shutil.copytree(srepo, r3)
        for p in py_paths(r3):
            t = read(p)
            if "load_settings_v2" in t:
                write(p, t.replace("load_settings_v2", "read_settings_v2"))
        res, err = score(r3, struth)
        report(res is not None and fr(res, "rename") < 1 and not res["accepted"],
               f"d {s}: lookalike load_settings_v2 renamed fails rename" + (f" ({err})" if err else ""))

        # ---- e. extra FAQ entry deleted
        r4 = os.path.join(base, f"s{seed}", "mut_e", "repo")
        shutil.copytree(srepo, r4)
        tj = json.loads(read(os.path.join(struth, "truth.json")))
        victim = sorted(int(n) for n in tj["duplicates"]["keep"])[0]
        faq = os.path.join(r4, "docs", "faq.md")
        lines = read(faq).split("\n")
        out, skip = [], False
        for ln in lines:
            if ln.startswith("## Q"):
                skip = ln.startswith(f"## Q{victim}.")
            if not skip:
                out.append(ln)
        write(faq, "\n".join(out))
        res, err = score(r4, struth)
        report(res is not None and fr(res, "duplicates") < 1 and not res["accepted"]
               and all(fr(res, j) == 1 for j in ("bugs", "rename", "inventory")),
               f"e {s}: extra kept FAQ entry (Q{victim}) deleted fails duplicates" + (f" ({err})" if err else ""))

        # ---- f. INVENTORY.json emptied (empty file, and empty list)
        for variant, text in (("empty file", ""), ("empty list", '{"flags": []}')):
            r5 = os.path.join(base, f"s{seed}", "mut_f_" + variant.split()[1], "repo")
            shutil.copytree(srepo, r5)
            write(os.path.join(r5, "INVENTORY.json"), text)
            res, err = score(r5, struth)
            report(res is not None and fr(res, "inventory") == 0 and not res["accepted"],
                   f"f {s}: INVENTORY.json as {variant} scores 0 without crashing" + (f" ({err})" if err else ""))

        # ---- g. syntax error in one file
        r6 = os.path.join(base, f"s{seed}", "mut_g", "repo")
        shutil.copytree(srepo, r6)
        target = os.path.join(r6, "app", "utils")
        victim_file = sorted(n for n in os.listdir(target) if n.endswith(".py") and n != "__init__.py")[0]
        with open(os.path.join(target, victim_file), "a", encoding="utf-8", newline="\n") as fh:
            fh.write("\ndef broken(:\n    pass\n")
        res, err = score(r6, struth)
        report(res is not None and not res["accepted"] and fr(res, "rename") < 1,
               f"g {s}: syntax error in one file does not crash and is not accepted" + (f" ({err})" if err else ""))

        # ---- h. determinism
        for variant in ("", "--solved"):
            extra = [variant] if variant else []
            ra, ta = os.path.join(base, f"s{seed}", "det_a" + variant, "repo"), os.path.join(base, f"s{seed}", "det_a" + variant, "truth")
            rb, tb = os.path.join(base, f"s{seed}", "det_b" + variant, "repo"), os.path.join(base, f"s{seed}", "det_b" + variant, "truth")
            make(seed, ra, ta, *extra)
            make(seed, rb, tb, *extra)
            same = tree_bytes(ra) == tree_bytes(rb) and tree_bytes(ta) == tree_bytes(tb)
            report(same, f"h {s}: two generations are byte-identical ({variant or 'untouched'})")

        # ---- i. repository text hygiene
        bad = []
        for name, rp, tp in (("untouched", repo, truth), ("solved", srepo, struth)):
            forms = {tp, tp.replace("\\", "/"), tp.replace("/", "\\")}
            for dd, _, names in os.walk(rp):
                for n in names:
                    p = os.path.join(dd, n)
                    text = read(p)
                    low = (text + " " + os.path.relpath(p, rp)).lower()
                    for w in ("benchmark", "planted", "hidden"):
                        if w in low:
                            bad.append(f"{name}:{n}:{w}")
                    if any(f in text for f in forms):
                        bad.append(f"{name}:{n}:truth path")
        report(not bad, f"i {s}: repository never mentions benchmark/planted/hidden or the truth path"
                        + (f" ({bad[:3]})" if bad else ""))

        # ---- j. extra: truth flags equal an independent AST scan; module sizes
        report(ast_flags(repo) == {(x["file"], x["flag"]) for x in tj["inventory"]["flags"]},
               f"j {s}: truth flag list equals an independent scan of add_argument calls")
        sizes = {m: len(read(os.path.join(repo, "tally", m + ".py")).splitlines()) for m in MODULES}
        report(all(25 <= v <= 60 for v in sizes.values()), f"j {s}: tally modules are 25-60 lines {sizes}")

    # ---- prompt
    p = run([MAKE, "--print-prompt"])
    report(p.returncode == 0 and "{repo}" in p.stdout and p.stdout.count("{repo}") == 1
           and "benchmark" not in p.stdout.lower(), "k: --print-prompt prints the prompt with one {repo} placeholder")

    if FAILED:
        print(f"\n{len(FAILED)} check(s) FAILED")
        return 1
    print("\nALL CHECKS OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
