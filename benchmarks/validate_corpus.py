#!/usr/bin/env python3
"""Validate a hand-written corpus of module triples for the corpus audit task.

usage:
  python -B validate_corpus.py --corpus <corpus_dir> --work <scratch_dir> [--package P]
  python -B validate_corpus.py --corpus <corpus_dir> [--package P] --list

Layout: <corpus>/<package>/<name>.py (correct), <name>.wrong.py (one public function changed) and
test_<name>.py (pytest tests). Prints one line per problem and the summary line
"N modules checked, K problems"; exits 0 only when K is 0. The corpus is never modified: the
files are copied into a package tree under --work and tested there.
"""
import argparse
import ast
import difflib
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

NAME_RE = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
FORBIDDEN_WORDS = ("benchmark", "planted", "hidden", "buggy", "mismatch", "wrong", "bug", "todo", "fixme")
BAD_USE = [
    (re.compile(r"\bopen\("), "open("),
    (re.compile(r"\brandom\b"), "random"),
    (re.compile(r"time\.time"), "time.time"),
    (re.compile(r"datetime\.now"), "datetime.now"),
    (re.compile(r"datetime\.today"), "datetime.today"),
    (re.compile(r"\binput\("), "input("),
    (re.compile(r"os\.environ"), "os.environ"),
]
MIN_LINES, MAX_LINES = 90, 130
N_PUBLIC = 4
MIN_TESTS, MIN_TESTS_DIFF = 3, 4
MAX_SIMILARITY = 0.60
STDLIB = getattr(sys, "stdlib_module_names", None) or frozenset()

DOCTEST_SCRIPT = """
import doctest, importlib, json, sys
sys.dont_write_bytecode = True
root = sys.argv[1]
sys.path.insert(0, root)
out = {}
finder = doctest.DocTestFinder(exclude_empty=True)
for name in sys.argv[2:]:
    try:
        mod = importlib.import_module(name)
        tried = failed = 0
        for t in finder.find(mod):
            runner = doctest.DocTestRunner(verbose=False)
            runner.run(t, out=lambda text: None)
            res = runner.summarize(verbose=False)
            tried += res.attempted
            failed += res.failed
        out[name] = [tried, failed]
    except Exception as exc:
        out[name] = [0, -1]
print(json.dumps(out))
"""


# ----------------------------------------------------------------------------------- helpers
def read_text(path):
    with open(path, "rb") as fh:
        return fh.read().decode("utf-8").replace("\r\n", "\n")


def public_functions(tree):
    return [n for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_")]


def split_docstring(fn):
    """Return (docstring node or None, remaining body)."""
    body = list(fn.body)
    if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
            and isinstance(body[0].value.value, str)):
        return body[0], body[1:]
    return None, body


def body_dump(fn):
    return "|".join(ast.dump(n) for n in split_docstring(fn)[1])


def doc_source(src, fn):
    node, _ = split_docstring(fn)
    return None if node is None else ast.get_source_segment(src, node)


def imported_roots(tree):
    roots = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            roots += [a.name.split(".")[0] for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            roots.append("." if n.level else (n.module or "").split(".")[0])
    return roots


def test_header(pkg, name):
    return ["import importlib, os",
            f'm = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.{pkg}.{name}"))']


def map_test_names(test_names, funcs):
    """Map test_<function>__<case> names to the public function (longest function name wins)."""
    out = {}
    for t in test_names:
        best = None
        for f in funcs:
            prefix = f"test_{f}__"
            if t.startswith(prefix) and len(t) > len(prefix) and (best is None or len(f) > len(best)):
                best = f
        out[t] = best
    return out


# ----------------------------------------------------------------------------------- static checks
def check_module(corpus, pkg, name):
    """All checks that do not execute code. Returns a record with 'problems'."""
    rec = {"pkg": pkg, "name": name, "problems": [], "loadable": False, "funcs": [], "diff": None,
           "docs": {}, "bodies": {}, "tests": {}, "correct_src": None, "wrong_src": None, "test_src": None,
           "test_names": []}
    problems = rec["problems"]

    def P(msg):
        problems.append(f"{pkg}/{name}: {msg}")

    for label, text in (("package", pkg), ("module", name)):
        if not NAME_RE.match(text) or "__" in text or text.startswith("test_"):
            P(f"{label} name {text!r} is not a plain lowercase identifier")
    files = {"correct": f"{name}.py", "wrong": f"{name}.wrong.py", "test": f"test_{name}.py"}
    src = {}
    for key, fn in files.items():
        path = os.path.join(corpus, pkg, fn)
        if not os.path.isfile(path):
            P(f"missing file {fn}")
            continue
        try:
            src[key] = read_text(path)
        except Exception as exc:
            P(f"cannot read {fn} ({type(exc).__name__})")
    rec["correct_src"], rec["wrong_src"], rec["test_src"] = src.get("correct"), src.get("wrong"), src.get("test")
    trees = {}
    for key, text in src.items():
        try:
            trees[key] = ast.parse(text)
        except SyntaxError as exc:
            P(f"{files[key]} does not parse (line {exc.lineno})")
    # ---- the two module files
    for key in ("correct", "wrong"):
        if key not in src:
            continue
        text, fn = src[key], files[key]
        n_lines = len(text.splitlines())
        if not MIN_LINES <= n_lines <= MAX_LINES:
            P(f"{fn} has {n_lines} lines, need {MIN_LINES} to {MAX_LINES}")
        low = text.lower()
        for word in FORBIDDEN_WORDS:
            if word in low:
                P(f"{fn} contains the word {word!r}")
        for rx, label in BAD_USE:
            if rx.search(text):
                P(f"{fn} uses {label}")
        tree = trees.get(key)
        if tree is None:
            continue
        if ast.get_docstring(tree) is None:
            P(f"{fn} has no module docstring")
        for root in sorted(set(imported_roots(tree))):
            if root == "." or (root not in STDLIB and root != "__future__"):
                P(f"{fn} imports {root or '(relative)'}, not in the standard library")
        pub = public_functions(tree)
        names = [f.name for f in pub]
        if len(set(names)) != len(names):
            P(f"{fn} defines a public function twice")
        if len(pub) != N_PUBLIC:
            P(f"{fn} has {len(pub)} public functions, need exactly {N_PUBLIC}")
        for f in pub:
            doc = ast.get_docstring(f, clean=False)
            if not doc:
                P(f"{fn}: {f.name} has no docstring")
                continue
            for need in ("Args:", "Returns:", ">>>"):
                if need not in doc:
                    P(f"{fn}: docstring of {f.name} lacks {need!r}")
    # ---- correct vs wrong
    ca, wa = trees.get("correct"), trees.get("wrong")
    if ca is not None:
        cfuncs = public_functions(ca)
        rec["funcs"] = [f.name for f in cfuncs]
        for f in cfuncs:
            rec["docs"][f.name] = ast.get_docstring(f, clean=True) or ""
            rec["bodies"][f.name] = body_dump(f)
    if ca is not None and wa is not None:
        if [f.name for f in public_functions(wa)] != rec["funcs"]:
            P("the public functions of the two files differ in name or order")
        elif len(ca.body) != len(wa.body):
            P("the two files have a different number of top-level statements")
        else:
            diffs = []
            for a, b in zip(ca.body, wa.body):
                both_pub = (isinstance(a, ast.FunctionDef) and isinstance(b, ast.FunctionDef)
                            and not a.name.startswith("_") and a.name == b.name)
                if both_pub:
                    if (ast.dump(a.args) != ast.dump(b.args) or [ast.dump(d) for d in a.decorator_list]
                            != [ast.dump(d) for d in b.decorator_list]
                            or ast.dump(a.returns or ast.Constant(None)) != ast.dump(b.returns or ast.Constant(None))):
                        P(f"{a.name}: signature differs between the files")
                    if (ast.get_docstring(a, clean=False) != ast.get_docstring(b, clean=False)
                            or doc_source(src["correct"], a) != doc_source(src["wrong"], b)):
                        P(f"{a.name}: docstring is not byte-identical in the two files")
                    if body_dump(a) != body_dump(b):
                        diffs.append(a.name)
                elif ast.dump(a) != ast.dump(b):
                    P("the files differ outside the body of a public function")
            if len(diffs) != 1:
                P(f"{len(diffs)} public functions differ between the files ({', '.join(diffs) or 'none'}), "
                  f"need exactly 1")
            else:
                rec["diff"] = diffs[0]
    # ---- the test file
    tt = trees.get("test")
    if "test" in src:
        lines = src["test"].split("\n")
        if lines[:2] != test_header(pkg, name):
            P(f"test_{name}.py does not start with the two required lines")
    if tt is not None:
        tests = [n.name for n in tt.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
        rec["test_names"] = tests
        if len(set(tests)) != len(tests):
            P("duplicate test names")
        for n in tt.body:
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_") and n.decorator_list:
                P(f"{n.name} has a decorator; tests must be plain functions")
        mapping = map_test_names(tests, rec["funcs"])
        rec["tests"] = {t: f for t, f in mapping.items() if f}
        for t, f in mapping.items():
            if f is None:
                P(f"test {t} does not follow test_<function>__<case> with a public function of the module")
        counts = {f: 0 for f in rec["funcs"]}
        for f in rec["tests"].values():
            counts[f] += 1
        for f, c in counts.items():
            need = MIN_TESTS_DIFF if f == rec["diff"] else MIN_TESTS
            if rec["funcs"] and c < need:
                P(f"{f} has {c} tests, need at least {need}")
    rec["loadable"] = (ca is not None and wa is not None and tt is not None)
    return rec


def scan(corpus, package=None):
    """Discover every module triple under the corpus and run the static checks on each."""
    recs, extra = [], []
    if not os.path.isdir(corpus):
        return recs, [f"corpus: folder not found: {corpus}"]
    pkgs = sorted(d for d in os.listdir(corpus)
                  if os.path.isdir(os.path.join(corpus, d)) and not d.startswith((".", "_")))
    if package is not None:
        if package not in pkgs:
            return recs, [f"corpus: package {package!r} not found"]
        pkgs = [package]
    for pkg in pkgs:
        names = set()
        for fn in os.listdir(os.path.join(corpus, pkg)):
            if not fn.endswith(".py") or fn == "__init__.py":
                continue
            stem = fn[:-3]
            if stem.endswith(".wrong"):
                names.add(stem[:-6])
            elif stem.startswith("test_"):
                names.add(stem[5:])
            else:
                names.add(stem)
        for name in sorted(names):
            recs.append(check_module(corpus, pkg, name))
    return recs, extra


# ----------------------------------------------------------------------------------- dynamic checks
def run_pytest(tree_root, tests_dir, work, label):
    """Run every test file in tests_dir against tree_root. Returns ({(stem, test): passed}, error)."""
    xml_path = os.path.join(work, f"{label}.xml")
    if os.path.exists(xml_path):
        os.remove(xml_path)
    env = dict(os.environ, PYTHONPATH=tree_root, PYTHONDONTWRITEBYTECODE="1")
    env.pop("MODULE_UNDER_TEST", None)
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q",
           "--basetemp", os.path.join(work, f"bt_{label}"), "--junitxml", xml_path,
           "-o", "junit_family=xunit1", tests_dir]
    try:
        proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired:
        return {}, f"pytest run against the {label} files timed out"
    if not os.path.isfile(xml_path):
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()[-1:] or [""]
        return {}, f"pytest produced no result file for the {label} files: {tail[0][:200]}"
    res = {}
    for c in ET.parse(xml_path).getroot().iter("testcase"):
        bad = any(c.find(t) is not None for t in ("failure", "error", "skipped"))
        res[((c.get("classname") or "").split(".")[-1], c.get("name"))] = not bad
    return res, None


def run_doctests(tree_root, modnames):
    import json
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPATH", None)
    proc = subprocess.run([sys.executable, "-B", "-I", "-c", DOCTEST_SCRIPT, tree_root] + modnames,
                          capture_output=True, text=True, env=env, timeout=900)
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except Exception:
        return {}


def dynamic_checks(recs, work):
    problems = []
    live = [r for r in recs if r["loadable"]]
    if not live:
        return problems
    base = os.path.join(os.path.abspath(work), "validate_corpus")
    if os.path.isdir(base):
        shutil.rmtree(base)
    tests_dir = os.path.join(base, "tests")
    os.makedirs(tests_dir)
    trees = {}
    for label, key in (("correct", "correct_src"), ("wrong", "wrong_src")):
        root = os.path.join(base, label)
        trees[label] = root
        os.makedirs(os.path.join(root, "ledgerkit"))
        open(os.path.join(root, "ledgerkit", "__init__.py"), "w").close()
        for pkg in sorted({r["pkg"] for r in live}):
            os.makedirs(os.path.join(root, "ledgerkit", pkg), exist_ok=True)
            open(os.path.join(root, "ledgerkit", pkg, "__init__.py"), "w").close()
        for r in live:
            with open(os.path.join(root, "ledgerkit", r["pkg"], r["name"] + ".py"), "wb") as fh:
                fh.write(r[key].encode("utf-8"))
    for r in live:
        with open(os.path.join(tests_dir, f"test_{r['pkg']}__{r['name']}.py"), "wb") as fh:
            fh.write(r["test_src"].encode("utf-8"))
    results = {}
    for label in ("correct", "wrong"):
        res, err = run_pytest(trees[label], tests_dir, base, label)
        if err:
            problems.append("corpus: " + err)
        results[label] = res
    for r in live:
        stem = f"test_{r['pkg']}__{r['name']}"
        who = f"{r['pkg']}/{r['name']}"
        for t in r["test_names"]:
            if not results["correct"].get((stem, t), False):
                problems.append(f"{who}: test {t} fails (or does not run) against {r['name']}.py")
        if r["diff"] is None:
            continue
        mine = [t for t, f in r["tests"].items() if f == r["diff"]]
        outcome = {t: results["wrong"].get((stem, t), False) for t in r["test_names"]}
        if mine and all(outcome[t] for t in mine):
            problems.append(f"{who}: no test of {r['diff']} fails against {r['name']}.wrong.py")
        if mine and not any(outcome[t] for t in mine):
            problems.append(f"{who}: no test of {r['diff']} passes against {r['name']}.wrong.py")
        for t, f in r["tests"].items():
            if f != r["diff"] and not outcome[t]:
                problems.append(f"{who}: test {t} of {f} fails against {r['name']}.wrong.py, "
                                f"but only {r['diff']} should differ")
    for label in ("correct", "wrong"):
        names = [f"ledgerkit.{r['pkg']}.{r['name']}" for r in live]
        got = run_doctests(trees[label], names)
        for r in live:
            key = f"ledgerkit.{r['pkg']}.{r['name']}"
            if key not in got:
                problems.append(f"{r['pkg']}/{r['name']}: doctest run produced no result for the {label} file")
            elif got[key][1] != 0:
                problems.append(f"{r['pkg']}/{r['name']}: doctest has failures against the {label} file")
    return problems


# ----------------------------------------------------------------------------------- corpus checks
def cross_checks(recs):
    problems = []
    live = [r for r in recs if r["correct_src"] is not None and r["funcs"]]
    seen_name, seen_body, seen_doc = {}, {}, {}
    for r in live:
        for f in r["funcs"]:
            who = f"{r['pkg']}/{r['name']}.{f}"
            prev = seen_name.setdefault((r["pkg"], f), who)
            if prev != who:
                problems.append(f"{who}: public function name already used by {prev} in package {r['pkg']}")
            prev = seen_body.setdefault(r["bodies"][f], who)
            if prev != who:
                problems.append(f"{who}: same normalized body as {prev}")
            doc = " ".join(r["docs"][f].split())
            prev = seen_doc.setdefault(doc, who)
            if prev != who:
                problems.append(f"{who}: same docstring as {prev}")
    lines = {}
    for r in live:
        lines[(r["pkg"], r["name"])] = [ln.strip() for ln in r["correct_src"].splitlines() if ln.strip()]
    keys = sorted(lines)
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            sm = difflib.SequenceMatcher(None, lines[ka], lines[kb], autojunk=False)
            if sm.real_quick_ratio() <= MAX_SIMILARITY or sm.quick_ratio() <= MAX_SIMILARITY:
                continue
            ratio = sm.ratio()
            if ratio > MAX_SIMILARITY:
                problems.append(f"{ka[0]}/{ka[1]} and {kb[0]}/{kb[1]} are {ratio:.0%} similar "
                                f"(limit {MAX_SIMILARITY:.0%})")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--package")
    ap.add_argument("--work", help="scratch folder for the temporary package tree (required unless --list)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    recs, extra = scan(os.path.abspath(a.corpus), a.package)
    if a.list:
        for r in recs:
            if not r["problems"]:
                print(f"{r['pkg']} {r['name']} {r['diff']}")
        for e in extra:
            print(e, file=sys.stderr)
        return 0
    if not a.work:
        ap.error("--work is required unless --list is given")
    problems = list(extra)
    for r in recs:
        problems += r["problems"]
    try:
        problems += dynamic_checks(recs, a.work)
    except Exception as exc:
        problems.append(f"corpus: test run failed ({type(exc).__name__}: {exc})")
    problems += cross_checks(recs)
    for p in problems:
        print(p)
    print(f"{len(recs)} modules checked, {len(problems)} problems")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
