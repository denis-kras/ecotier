#!/usr/bin/env python3
"""Assemble the corpus audit task: one repository plus its ground truth, from a hand-written corpus.

usage:
  python make_corpus_task.py --corpus <corpus_dir> --seed N --modules M --repo <repo_dir> --truth <truth_dir>
                             [--solved | --solved-list-only | --solved-fix-only]
  python make_corpus_task.py --print-prompt

The repository is the package ledgerkit/<package>/<name>.py plus README.md; the truth folder holds
truth.json, conftest.py and tests/test_<package>__<name>.py (the hidden tests, which import the
repository through BENCH_REPO). The prompt is the one make_audit.py prints.
"""
import argparse
import importlib.util
import json
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))

README = (
    "# ledgerkit\n\n"
    "Small helper routines for everyday business code, grouped into subpackages. Each module holds four\n"
    "documented functions, and the docstrings state how every function behaves.\n\n"
    "Requires Python 3 and nothing else.\n"
)
CONFTEST = (
    '"""Puts the repository named by the BENCH_REPO environment variable on the import path."""\n'
    "import os\nimport sys\n\n"
    "sys.dont_write_bytecode = True\n"
    '_REPO = os.environ.get("BENCH_REPO", "")\n'
    "if _REPO and _REPO not in sys.path:\n"
    "    sys.path.insert(0, _REPO)\n"
)


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def round_robin(rng, by_pkg, count):
    """Take count items, cycling over the packages (in a seeded order) so the spread is as even as possible."""
    pkgs = sorted(by_pkg)
    rng.shuffle(pkgs)
    pools = {}
    for p in pkgs:
        pools[p] = list(by_pkg[p])
        rng.shuffle(pools[p])
    out = []
    while len(out) < count:
        took = False
        for p in pkgs:
            if pools[p] and len(out) < count:
                out.append(pools[p].pop())
                took = True
        if not took:
            break
    return out


def build(corpus, seed, n_modules, solved_fix, solved_list):
    """Return (repo_files, truth_files, truth_json). Raises SystemExit with a clear message on bad input."""
    vc = load("validate_corpus", "validate_corpus.py")
    recs, extra = vc.scan(corpus)
    for e in extra:
        raise SystemExit(e)
    valid = [r for r in recs if not r["problems"]]
    if n_modules < 4:
        raise SystemExit("--modules must be at least 4")
    if len(valid) < n_modules:
        raise SystemExit(f"the corpus has {len(valid)} valid modules, fewer than the {n_modules} asked for "
                         f"(run validate_corpus.py to see the problems in the other {len(recs) - len(valid)})")
    rng = random.Random(f"corpus-task-{seed}")
    by_pkg = {}
    for r in valid:
        by_pkg.setdefault(r["pkg"], []).append(r["name"])
    for p in by_pkg:
        by_pkg[p].sort()
    chosen = round_robin(rng, {p: [(p, n) for n in names] for p, names in by_pkg.items()}, n_modules)
    chosen.sort()
    per = {}
    for p, n in chosen:
        per.setdefault(p, []).append((p, n))
    wrong_set = set(round_robin(rng, per, n_modules // 4))
    recmap = {(r["pkg"], r["name"]): r for r in valid}

    repo = {"ledgerkit/__init__.py": '"""ledgerkit: small helper routines."""\n', "README.md": README}
    for p in sorted(per):
        repo[f"ledgerkit/{p}/__init__.py"] = f'"""{p.capitalize()} routines."""\n'
    truth_files = {"conftest.py": CONFTEST}
    wrong_list, funcs, tests = [], [], {}
    for p, n in chosen:
        r = recmap[(p, n)]
        path = f"ledgerkit/{p}/{n}.py"
        is_wrong = (p, n) in wrong_set
        use_wrong = is_wrong and not solved_fix
        repo[path] = r["wrong_src"] if use_wrong else r["correct_src"]
        stem = f"test_{p}__{n}"
        truth_files[f"tests/{stem}.py"] = r["test_src"]
        for f in r["funcs"]:
            fw = is_wrong and f == r["diff"]
            funcs.append({"file": path, "function": f, "wrong": fw})
            if fw:
                wrong_list.append({"file": path, "function": f, "docstring": r["docs"][f]})
        for t, f in sorted(r["tests"].items()):
            tests[f"{stem}::{t}"] = {"file": path, "function": f, "wrong": is_wrong and f == r["diff"]}
    wrong_list.sort(key=lambda w: (w["file"], w["function"]))
    if solved_list:
        repo["MISMATCHES.json"] = json.dumps(
            {"mismatches": [{"file": w["file"], "function": w["function"]} for w in wrong_list]}, indent=1) + "\n"
    tj = {"seed": seed, "modules": n_modules, "wrong": wrong_list, "functions": funcs, "tests": tests,
          "counts": {"functions": len(funcs), "wrong": len(wrong_list), "tests": len(tests)}}
    return repo, truth_files, tj


def write_tree(root, files):
    for rel, text in sorted(files.items()):
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(text.encode("utf-8"))


def nonempty_dir(path):
    return os.path.isdir(path) and bool(os.listdir(path))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--repo")
    ap.add_argument("--truth")
    ap.add_argument("--modules", type=int, default=80)
    ap.add_argument("--solved", action="store_true")
    ap.add_argument("--solved-list-only", action="store_true")
    ap.add_argument("--solved-fix-only", action="store_true")
    ap.add_argument("--print-prompt", action="store_true")
    a = ap.parse_args(argv)
    if a.print_prompt:
        sys.stdout.write(load("make_audit", "make_audit.py").PROMPT + "\n")
        return 0
    if not a.corpus or not a.repo or not a.truth:
        ap.error("--corpus, --repo and --truth are required")
    if sum([a.solved, a.solved_list_only, a.solved_fix_only]) > 1:
        ap.error("use at most one of --solved, --solved-list-only, --solved-fix-only")
    for d in (a.repo, a.truth):
        if nonempty_dir(d):
            print(f"refusing to write into non-empty folder {d}", file=sys.stderr)
            return 2
    fixed = a.solved or a.solved_fix_only
    listed = a.solved or a.solved_list_only
    try:
        repo, truth_files, tj = build(os.path.abspath(a.corpus), a.seed, a.modules, fixed, listed)
    except SystemExit as exc:
        print(f"make_corpus_task: {exc}", file=sys.stderr)
        return 2
    write_tree(a.repo, repo)
    write_tree(a.truth, truth_files)
    with open(os.path.join(a.truth, "truth.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(tj, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
