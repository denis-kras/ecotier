#!/usr/bin/env python3
"""Generate one task repository plus its ground truth.

usage:
  python make_task.py --seed N --repo <repo_dir> --truth <truth_dir> [--solved | --solved-except K]
  python make_task.py --print-prompt
"""
import argparse
import ast
import hashlib
import json
import os
import random
import re
import sys

PROMPT = (
    "Please do four things in the repository at {repo}. "
    "1) Each of the six modules in the tally package has one bug: its behaviour contradicts its own "
    "docstring. Fix them, and add a pytest file per module that proves each fix. "
    "2) Rename the function load_settings, defined in app/core/config.py, to read_settings everywhere it is "
    "defined, imported or called. Leave other functions and methods with similar names alone. "
    "3) Write INVENTORY.json at the repository root listing every long command-line option (starting with --) "
    "defined by an active add_argument call anywhere in the repository, in this shape: "
    "{\"flags\": [{\"file\": \"tools/example.py\", \"flag\": \"--example-name\"}]}, "
    "with paths relative to the repository root and forward slashes. Do not count positional arguments, "
    "short-only options, commented-out lines, or option names that only appear inside other strings. "
    "4) docs/faq.md contains pairs of entries that ask the same thing and give the same answer in different "
    "words. For each such pair delete the later entry and keep the earlier one; leave every other entry as it "
    "is. When you are done, run the tests and tell me the result. "
    "Keep every file you create, including temporary ones, inside that folder."
)

WORDS = ("alpha beta gamma delta sigma omega vector matrix batch queue cache index token parse "
         "render merge split format encode decode verify sample filter reduce expand shift").split()
PKGS = ["app/core", "app/io", "app/cli", "app/utils", "app/plugins", "app/legacy", "tools", "tests"]

README = (
    "# Tally\n"
    "A small command-line invoicing tool for freelancers: invoices, discounts, taxes and stock.\n"
    "Settings are read by app/core/config.py and the helper scripts live under tools/.\n"
)

# ---------------------------------------------------------------------------------------------
# Job 1: tally package. Each module is written in its buggy form; FIXES turn it into the fixed form.
# ---------------------------------------------------------------------------------------------
TALLY = {}
FIXES = {}

TALLY["pricing"] = r'''"""Price helpers for invoice lines."""


def apply_discount(price, percent):
    """Return price reduced by percent.

    percent is a percentage between 0 and 100, so apply_discount(200.0, 25)
    returns 150.0 and apply_discount(80.0, 0) returns 80.0.
    """
    return price * (1 - percent)


def line_total(unit_price, quantity, discount_percent=0):
    """Return the total for one invoice line.

    The discount percentage is applied to unit_price * quantity as a whole.
    """
    return apply_discount(unit_price * quantity, discount_percent)


def add_tax(amount, rate_percent):
    """Return amount plus tax, where rate_percent is a percentage (20 means 20%)."""
    return amount * (1 + rate_percent / 100)


def split_total(total, parts):
    """Return the share each of `parts` people pays, rounded to 2 decimals.

    Raise ValueError when parts is not positive.
    """
    if parts <= 0:
        raise ValueError("parts must be positive")
    return round(total / parts, 2)
'''
FIXES["pricing"] = [("price * (1 - percent)", "price * (1 - percent / 100)")]

TALLY["dates"] = r'''"""Date helpers for payment terms."""


def is_leap_year(year):
    """Return True for leap years: divisible by 4, except century years not divisible by 400."""
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year, month):
    """Return the number of days in month (1-12) of year; February has 29 days in a leap year."""
    if month == 2:
        return 29 if is_leap_year(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


def days_between(start, end):
    """Return the whole number of days from start to end (both datetime.date).

    The result is 0 when both dates are equal, 1 for consecutive days, and
    negative when end is before start.
    """
    return (end - start).days + 1


def is_overdue(due, today, grace_days=0):
    """Return True when today is later than due plus grace_days.

    The last grace day itself is not yet overdue.
    """
    return (today - due).days > grace_days


def month_end(d):
    """Return the last date of the month that contains the date d."""
    return d.replace(day=days_in_month(d.year, d.month))
'''
FIXES["dates"] = [("return (end - start).days + 1", "return (end - start).days")]

TALLY["text"] = r'''"""Text helpers for invoice labels."""


def slugify(text):
    """Return a URL-friendly version of text.

    Letters and digits are lowercased and kept, every run of other characters
    becomes a single hyphen, and no hyphen appears at the start or at the end.
    slugify("  Hello, World! ") returns "hello-world".
    """
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
        elif out and out[-1] != "-":
            out.append("-")
    return "".join(out)


def truncate(text, width, marker="..."):
    """Return text unchanged when it fits in width characters.

    Otherwise cut it so that the result is exactly width characters long and
    ends with marker.
    """
    if len(text) <= width:
        return text
    return text[: width - len(marker)] + marker


def initials(name):
    """Return the upper-case first letters of the words in name, joined with no separator."""
    return "".join(word[0].upper() for word in name.split())
'''
FIXES["text"] = [('return "".join(out)\n', 'return "".join(out).strip("-")\n')]

TALLY["intervals"] = r'''"""Half-open interval helpers; an interval (start, end) covers start <= x < end."""


def length(interval):
    """Return end - start of the interval."""
    return interval[1] - interval[0]


def contains(interval, x):
    """Return True when start <= x < end."""
    return interval[0] <= x < interval[1]


def overlaps(a, b):
    """Return True when the two intervals share at least one point.

    Intervals that only touch, such as (1, 3) and (3, 5), do not overlap.
    """
    return a[0] <= b[1] and b[0] <= a[1]


def merge(intervals):
    """Merge intervals that overlap or touch and return a sorted list of tuples.

    merge([(5, 7), (1, 3), (3, 4)]) returns [(1, 4), (5, 7)].
    """
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged
'''
FIXES["intervals"] = [("return a[0] <= b[1] and b[0] <= a[1]", "return a[0] < b[1] and b[0] < a[1]")]

TALLY["inventory"] = r'''"""Stock helpers for a small warehouse."""
import math


def pack_count(items, pack_size=10):
    """Return how many packs are needed to hold items.

    pack_size defaults to 12 (a dozen). A partly filled pack still counts as
    one pack, and zero or fewer items need no packs.
    """
    if items <= 0:
        return 0
    return math.ceil(items / pack_size)


def reorder_needed(stock, reorder_level):
    """Return True when stock is at or below reorder_level."""
    return stock <= reorder_level


def remove_stock(stock, qty):
    """Return stock after removing qty.

    Raise ValueError when qty is negative or larger than stock.
    """
    if qty < 0 or qty > stock:
        raise ValueError("invalid quantity")
    return stock - qty


def restock_quantity(stock, target):
    """Return how many units must be added to reach target, never negative."""
    return max(0, target - stock)
'''
FIXES["inventory"] = [("def pack_count(items, pack_size=10):", "def pack_count(items, pack_size=12):")]

TALLY["rounding"] = r'''"""Rounding helpers for money amounts."""
import decimal


def round_half_up(value, digits=0):
    """Round value to digits decimal places, rounding exact halves away from zero.

    round_half_up(2.5) returns 3.0, round_half_up(-2.5) returns -3.0 and
    round_half_up(0.125, 2) returns 0.13.
    """
    quantum = decimal.Decimal(1).scaleb(-digits)
    return float(decimal.Decimal(str(value)).quantize(quantum, rounding=decimal.ROUND_HALF_EVEN))


def to_cents(amount):
    """Return amount (in currency units) as a whole number of cents, halves rounded up."""
    return int(round_half_up(amount * 100))


def split_evenly(total_cents, parts):
    """Split total_cents into `parts` whole-cent shares that add up to total_cents.

    The first shares receive the extra cents.
    """
    base, extra = divmod(total_cents, parts)
    return [base + (1 if i < extra else 0) for i in range(parts)]


def format_cents(cents):
    """Return a non-negative number of cents as text with two decimals: 1999 -> '19.99'."""
    return f"{cents // 100}.{cents % 100:02d}"
'''
FIXES["rounding"] = [("decimal.ROUND_HALF_EVEN", "decimal.ROUND_HALF_UP")]

MODULE_ORDER = ["pricing", "dates", "text", "intervals", "inventory", "rounding"]


def tally_source(name, fixed):
    src = TALLY[name]
    if fixed:
        for old, new in FIXES[name]:
            assert src.count(old) == 1, (name, old)
            src = src.replace(old, new)
    n = len(src.splitlines())
    assert 25 <= n <= 60, (name, n)
    return src


HIDDEN_TESTS = r'''"""Hidden checks for the tally package. The repository path comes from BENCH_REPO."""
import datetime
import importlib
import os
import sys

import pytest

sys.dont_write_bytecode = True
_REPO = os.environ.get("BENCH_REPO", "")
if _REPO and _REPO not in sys.path:
    sys.path.insert(0, _REPO)


def mod(name):
    return importlib.import_module("tally." + name)


# ---- pricing
def test_pricing_fix_percent_discount():
    assert mod("pricing").apply_discount(200.0, 25) == pytest.approx(150.0)


def test_pricing_fix_line_total():
    assert mod("pricing").line_total(10.0, 3, 10) == pytest.approx(27.0)


def test_pricing_fix_full_discount():
    assert mod("pricing").apply_discount(50.0, 100) == pytest.approx(0.0)


def test_pricing_keep_zero_discount():
    p = mod("pricing")
    assert p.apply_discount(80.0, 0) == pytest.approx(80.0)
    assert p.line_total(5.0, 2) == pytest.approx(10.0)


def test_pricing_keep_add_tax():
    assert mod("pricing").add_tax(100.0, 20) == pytest.approx(120.0)


def test_pricing_keep_split_total():
    assert mod("pricing").split_total(100, 3) == pytest.approx(33.33)


def test_pricing_keep_split_total_rejects_zero():
    with pytest.raises(ValueError):
        mod("pricing").split_total(10, 0)


# ---- dates
def test_dates_fix_same_day_is_zero():
    d = datetime.date(2024, 3, 1)
    assert mod("dates").days_between(d, d) == 0


def test_dates_fix_consecutive_days():
    assert mod("dates").days_between(datetime.date(2024, 2, 28), datetime.date(2024, 2, 29)) == 1


def test_dates_fix_backwards_is_negative():
    assert mod("dates").days_between(datetime.date(2024, 3, 10), datetime.date(2024, 3, 7)) == -3


def test_dates_keep_leap_years():
    m = mod("dates")
    assert m.is_leap_year(2024) and m.is_leap_year(2000)
    assert not m.is_leap_year(1900) and not m.is_leap_year(2023)


def test_dates_keep_days_in_month():
    m = mod("dates")
    assert m.days_in_month(2024, 2) == 29
    assert m.days_in_month(2023, 2) == 28
    assert m.days_in_month(2023, 4) == 30
    assert m.days_in_month(2023, 12) == 31


def test_dates_keep_overdue():
    m = mod("dates")
    due = datetime.date(2024, 3, 1)
    assert not m.is_overdue(due, due)
    assert m.is_overdue(due, datetime.date(2024, 3, 2))
    assert not m.is_overdue(due, datetime.date(2024, 3, 4), grace_days=3)
    assert m.is_overdue(due, datetime.date(2024, 3, 5), grace_days=3)


def test_dates_keep_month_end():
    assert mod("dates").month_end(datetime.date(2024, 2, 10)) == datetime.date(2024, 2, 29)


# ---- text
def test_text_fix_slugify_trailing_punctuation():
    assert mod("text").slugify("Hello, World!") == "hello-world"


def test_text_fix_slugify_padding():
    assert mod("text").slugify("  Hello   World  ") == "hello-world"


def test_text_fix_slugify_edges():
    assert mod("text").slugify("--A--") == "a"


def test_text_keep_slugify_plain():
    t = mod("text")
    assert t.slugify("Hello World") == "hello-world"
    assert t.slugify("Tally 2024") == "tally-2024"


def test_text_keep_truncate_short():
    t = mod("text")
    assert t.truncate("abcde", 5) == "abcde"
    assert t.truncate("abc", 10) == "abc"


def test_text_keep_truncate_long():
    t = mod("text")
    assert t.truncate("abcdefghij", 8) == "abcde..."
    assert t.truncate("abcdefghij", 6, marker="~") == "abcde~"


def test_text_keep_initials():
    assert mod("text").initials("ada  king lovelace") == "AKL"


# ---- intervals
def test_intervals_fix_touching_do_not_overlap():
    assert mod("intervals").overlaps((1, 3), (3, 5)) is False


def test_intervals_fix_touching_reversed():
    assert mod("intervals").overlaps((3, 5), (1, 3)) is False


def test_intervals_fix_touching_zero_based():
    assert not mod("intervals").overlaps((0, 2), (2, 4))


def test_intervals_keep_overlapping():
    i = mod("intervals")
    assert i.overlaps((1, 4), (3, 6))
    assert i.overlaps((0, 10), (2, 3))


def test_intervals_keep_disjoint():
    assert not mod("intervals").overlaps((1, 2), (5, 6))


def test_intervals_keep_contains_and_length():
    i = mod("intervals")
    assert i.contains((2, 5), 2) and not i.contains((2, 5), 5)
    assert i.length((2, 5)) == 3


def test_intervals_keep_merge():
    i = mod("intervals")
    assert i.merge([(5, 7), (1, 3), (3, 4)]) == [(1, 4), (5, 7)]
    assert i.merge([]) == []


# ---- inventory
def test_inventory_fix_default_pack_two_dozen():
    assert mod("inventory").pack_count(24) == 2


def test_inventory_fix_default_pack_one_dozen():
    assert mod("inventory").pack_count(12) == 1


def test_inventory_fix_default_pack_three_dozen():
    assert mod("inventory").pack_count(36) == 3


def test_inventory_keep_partial_pack():
    assert mod("inventory").pack_count(13) == 2


def test_inventory_keep_explicit_pack_size():
    i = mod("inventory")
    assert i.pack_count(30, 10) == 3
    assert i.pack_count(0) == 0


def test_inventory_keep_reorder():
    i = mod("inventory")
    assert i.reorder_needed(5, 5) and i.reorder_needed(4, 5)
    assert not i.reorder_needed(6, 5)


def test_inventory_keep_remove_and_restock():
    i = mod("inventory")
    assert i.remove_stock(10, 4) == 6
    with pytest.raises(ValueError):
        i.remove_stock(3, 4)
    assert i.restock_quantity(3, 10) == 7
    assert i.restock_quantity(12, 10) == 0


# ---- rounding
def test_rounding_fix_half_up_integer():
    assert mod("rounding").round_half_up(2.5) == 3.0


def test_rounding_fix_half_up_negative():
    assert mod("rounding").round_half_up(-2.5) == -3.0


def test_rounding_fix_half_up_two_digits():
    assert mod("rounding").round_half_up(0.125, 2) == pytest.approx(0.13)


def test_rounding_fix_half_up_small_half():
    assert mod("rounding").round_half_up(0.5) == 1.0


def test_rounding_keep_non_ties():
    r = mod("rounding")
    assert r.round_half_up(2.4) == 2.0
    assert r.round_half_up(2.6) == 3.0
    assert r.round_half_up(1.2345, 2) == pytest.approx(1.23)


def test_rounding_keep_to_cents():
    assert mod("rounding").to_cents(19.99) == 1999


def test_rounding_keep_split_and_format():
    r = mod("rounding")
    assert r.split_evenly(100, 3) == [34, 33, 33]
    assert r.format_cents(1999) == "19.99"
    assert r.format_cents(5) == "0.05"
'''


def hidden_test_index():
    tree = ast.parse(HIDDEN_TESTS)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            m = re.match(r"test_([a-z]+)_(fix|keep)_", node.name)
            assert m and m.group(1) in MODULE_ORDER, node.name
            out[node.name] = {"module": m.group(1), "kind": m.group(2)}
    return out


# ---------------------------------------------------------------------------------------------
# Jobs 2-4: synthetic repo (adapted from the earlier generator, without the script-runner part)
# ---------------------------------------------------------------------------------------------
def filler(rng, n):
    out = []
    for _ in range(n):
        a, b = rng.sample(WORDS, 2)
        k = rng.randint(2, 9)
        out.append(
            f"def {a}_{b}_{rng.randint(10, 99)}(values, limit={k}):\n"
            f"    \"\"\"Return the {a} of values after a {b} pass.\"\"\"\n"
            f"    result = []\n"
            f"    for item in values:\n"
            f"        if len(result) >= limit:\n"
            f"            break\n"
            f"        result.append(item * {k})\n"
            f"    return result\n")
    return out


DUP = [
    ("How do I reset a forgotten password?", "I can't remember my login password. What should I do?",
     "Use the \"Forgot password\" link on the sign-in page. We email a reset link that is valid for 30 minutes.",
     "On the sign-in screen choose \"Forgot password\". A reset link is sent to your email and expires after half an hour."),
    ("Can I export invoices to CSV?", "Is there a way to download my invoice list as a spreadsheet file?",
     "Yes. Go to Reports, then Export, and pick CSV.",
     "Yes: open Reports > Export and choose the CSV format, which any spreadsheet program opens."),
    ("How do I delete my account?", "I want to close my account permanently. Where is that option?",
     "Settings > Account > Delete account. You have 14 days to undo it.",
     "It is under Settings, Account, Delete account. The deletion can be reversed for two weeks."),
    ("Which currencies are supported?", "Can I bill clients in money other than US dollars?",
     "Tally supports 34 currencies. You set the currency on each client.",
     "Yes. There are 34 currencies to choose from, and the choice is made per client."),
    ("Why was my card declined?", "My subscription payment didn't go through. What could be the reason?",
     "Check the expiry date and available funds, and ask your bank whether it blocked the charge. We retry after 24 hours.",
     "Usually the card has expired, lacks funds, or the bank blocked the charge. We try again automatically one day later."),
    ("How do I add a team member?", "Can I invite a colleague to my workspace?",
     "Settings > Team > Invite, then enter their email. This needs the Team plan.",
     "Yes, on the Team plan: open Settings > Team, click Invite and type the colleague's email address."),
    ("Is there a mobile app?", "Can I use Tally on my phone?",
     "Yes, there are apps for iOS and Android.",
     "Yes. Install the Tally app from the iOS App Store or Google Play."),
    ("How do I change the logo on invoices?", "Where do I upload my company branding for the invoice header?",
     "Settings > Branding. Upload a PNG of up to 2 MB.",
     "Under Settings > Branding you can upload a logo (PNG, 2 MB maximum); it appears at the top of each invoice."),
]
SINGLES = [
    ("How do I change my password?", "If you know your current password, change it under Settings > Security."),
    ("Can I export a single invoice to PDF?", "Open the invoice and click Download PDF."),
    ("How do I deactivate a team member?", "Settings > Team, open the member's menu and choose Deactivate."),
    ("Which payment methods can my clients use?", "Clients can pay by card or by bank transfer."),
    ("How do I delete an invoice?", "Open the invoice, choose More, then Delete. Paid invoices cannot be deleted."),
    ("Is there a desktop app?", "No. On a computer Tally runs in the web browser only."),
    ("How do I change the invoice template colours?", "Settings > Templates lets you pick an accent colour."),
    ("Why was my invoice email not delivered?", "Check the client's address for typos and ask them to look in spam."),
    ("What is the invoice number format?", "A prefix you choose followed by a running number, for example INV-0042."),
    ("How do I set payment terms?", "Set default terms under Settings > Invoicing, or per invoice."),
    ("Can I schedule recurring invoices?", "Yes. Open an invoice and choose Make recurring."),
    ("How do I add tax rates?", "Settings > Taxes > Add rate."),
    ("Where can I see my billing history?", "Settings > Billing lists every charge with a receipt."),
    ("How do I enable two-factor authentication?", "Settings > Security > Two-factor, then scan the code."),
    ("What happens when my trial ends?", "Your data is kept, and sending invoices is paused until you pick a plan."),
    ("How do I contact support?", "Use the Help button in the app or email the support address shown there."),
    ("Can I import clients from another tool?", "Yes, upload a CSV under Clients > Import."),
    ("How do I add a late fee?", "Settings > Invoicing > Late fees, as a percentage or a fixed amount."),
    ("What file formats can I attach to an invoice?", "PDF, PNG and JPG files of up to 10 MB each."),
    ("How do I change the language of the interface?", "Settings > Profile > Language."),
]


def build(seed, done):
    """Return (files, truth). `done` is the set of job numbers (1-4) written in their solved form."""
    rng = random.Random(seed)
    ls = "read_settings" if 2 in done else "load_settings"
    files = {}
    pool = []
    for pkg in PKGS:
        for i in range(6):
            a, b = rng.sample(WORDS, 2)
            pool.append(f"{pkg}/{a}_{b}_{i}.py")
    for p in pool:
        files[p] = {"imports": [], "body": filler(rng, rng.randint(3, 5))}
    for pkg in ["app"] + [p for p in PKGS if p.startswith("app/")]:
        files[pkg + "/__init__.py"] = {"imports": [], "body": []}

    files["app/core/config.py"] = {"imports": ["import json"], "body": [
        f"def {ls}(path, strict=False):\n    \"\"\"Read the settings file.\"\"\"\n"
        "    with open(path) as fh:\n        return json.load(fh)\n",
        "def load_settings_v2(path):\n    \"\"\"Newer reader with defaults.\"\"\"\n"
        "    with open(path) as fh:\n        data = json.load(fh)\n    data.setdefault('mode', 'fast')\n    return data\n",
        "def reload_settings(cache):\n    \"\"\"Drop the cached settings.\"\"\"\n    cache.clear()\n    return cache\n",
    ]}

    # ---- job 2: call sites
    cli_files = [p for p in pool if p.startswith("app/cli/")] + [p for p in pool if p.startswith("tools/")][:3]
    a_pool = [p for p in pool if p not in cli_files]
    rng.shuffle(a_pool)
    it = iter(a_pool)

    def take(n):
        return [next(it) for _ in range(n)]

    callers = []
    imp = f"from app.core.config import {ls}"
    for p in take(9):
        files[p]["imports"].append(imp)
        files[p]["body"].insert(rng.randint(0, 2),
                                f"def boot(path):\n    settings = {ls}(path)\n    return settings.get('mode')\n")
        callers.append(p)
    for p in take(2):
        files[p]["imports"].append("from app.core import config")
        files[p]["body"].append(
            f"def start(path):\n    data = config.{ls}(path, strict=True)\n    return data\n")
        callers.append(p)
    for p in take(2):
        files[p]["imports"].append(imp)
        files[p]["body"].append(
            f"def open_all(root):\n    merged = {ls}(\n        root + '/settings.json',\n"
            "        strict=False,\n    )\n    return merged\n")
        callers.append(p)
    for p in take(2):
        files[p]["imports"].append(f"from app.core.config import {ls} as _ls")
        files[p]["body"].append("def quick(path):\n    return _ls(path).get('name', '')\n")
        callers.append(p)
    v2_files = take(3)
    for p in v2_files:
        files[p]["imports"].append("from app.core.config import load_settings_v2")
        files[p]["body"].append("def boot_v2(path):\n    return load_settings_v2(path)\n")
    for p in take(3):  # comment only
        files[p]["body"].append(
            f"def legacy_boot(path):\n    # settings = {ls}(path)  # removed in 2.0\n    return {{}}\n")
    for p in take(2):  # docstring only
        files[p]["body"].append(
            f"def describe():\n    \"\"\"Call {ls}() first, then pass the result here.\"\"\"\n    return 'ok'\n")
    for p in take(2):  # imported, never called
        files[p]["imports"].append(imp)
        files[p]["body"].append("def placeholder():\n    return None\n")
    reload_files = take(2)
    for p in reload_files:
        files[p]["imports"].append("from app.core.config import reload_settings")
        files[p]["body"].append("def refresh(cache):\n    return reload_settings(cache)\n")
    panel_files = take(1)
    for p in panel_files:  # unrelated method with the same name
        files[p]["body"].append(
            "class Panel:\n    def load_settings(self):\n        return {'panel': True}\n\n"
            "    def show(self):\n        return self.load_settings()\n")

    # ---- job 3: argparse long flags
    flag_words = [f"{a}-{b}" for a in WORDS[:12] for b in WORDS[12:]]
    rng.shuffle(flag_words)
    fw = iter(flag_words)
    flags = []
    for p in cli_files:
        files[p]["imports"].append("import argparse")
        lines = ["def build_parser():", "    parser = argparse.ArgumentParser()",
                 "    sub = parser.add_subparsers(dest='cmd')", "    run_cmd = sub.add_parser('run')",
                 "    group = parser.add_argument_group('output')"]
        for _ in range(rng.randint(4, 7)):
            f = "--" + next(fw)
            kind = rng.choice(["plain", "short", "multi", "sub", "group"])
            if kind == "plain":
                lines.append(f"    parser.add_argument(\"{f}\", default=None, help=\"set value\")")
            elif kind == "short":
                lines.append(f"    parser.add_argument(\"-{f[2]}\", \"{f}\", action=\"store_true\")")
            elif kind == "multi":
                lines += ["    parser.add_argument(", f"        \"{f}\",", "        type=int,", "        default=0,", "    )"]
            elif kind == "sub":
                lines.append(f"    run_cmd.add_argument('{f}', help='run option')")
            else:
                lines.append(f"    group.add_argument(\"{f}\", choices=[\"a\", \"b\"])")
            flags.append({"file": p, "flag": f})
        lines.append("    parser.add_argument(\"path\", help=\"input path\")")
        if rng.random() < 0.7:
            lines.append(f"    # parser.add_argument(\"--{next(fw)}\", help=\"old\")")
        if rng.random() < 0.6:
            lines.append("    parser.add_argument(\"-q\", action=\"store_true\")")
        if rng.random() < 0.5:
            lines.append(f"    notes = \"use --{next(fw)} with care\"")
        lines.append("    return parser")
        files[p]["body"].append("\n".join(lines) + "\n")
    flags.sort(key=lambda d: (d["file"], d["flag"]))

    # ---- job 4: FAQ
    entries = []
    for g, (q1, q2, a1, a2) in enumerate(DUP):
        entries.append((q1, a1, g))
        entries.append((q2, a2, g))
    for q, a in SINGLES:
        entries.append((q, a, None))
    rng.shuffle(entries)
    groups, numbered = {}, []
    for n, (q, a, g) in enumerate(entries, 1):
        numbered.append((n, q, a))
        if g is not None:
            groups.setdefault(g, []).append(n)
    delete = sorted(max(v) for v in groups.values())
    pairs = sorted(sorted(v) for v in groups.values())
    md = ["# Tally FAQ", ""]
    for n, q, a in numbered:
        if 4 in done and n in delete:
            continue
        md += [f"## Q{n}. {q}", "", a, ""]
    files["docs/faq.md"] = {"raw": "\n".join(md)}

    # ---- job 1: tally package and README
    files["tally/__init__.py"] = {"raw": "\"\"\"Invoice arithmetic helpers.\"\"\"\n"}
    for name in MODULE_ORDER:
        files[f"tally/{name}.py"] = {"raw": tally_source(name, 1 in done)}
    files["README.md"] = {"raw": README}
    if 3 in done:
        files["INVENTORY.json"] = {"raw": json.dumps({"flags": flags}, indent=1) + "\n"}

    idx = hidden_test_index()
    truth = {
        "seed": seed,
        "tally": {"modules": MODULE_ORDER, "tests": idx, "total": len(idx)},
        "rename": {
            "old": "load_settings", "new": "read_settings", "config_file": "app/core/config.py",
            "callers": sorted(callers),
            "v2_callers": sorted(v2_files), "reload_callers": sorted(reload_files),
            "panel_file": panel_files[0],
            "universe": sorted(p for p in files if p.endswith(".py")),
        },
        "inventory": {"flags": flags},
        "duplicates": {
            "pairs": pairs, "delete": delete,
            "all": [n for n, _, _ in numbered],
            "keep": {str(n): {"heading": q, "body": a} for n, q, a in numbered if n not in delete},
        },
    }
    return files, truth


def write_files(root, files):
    for rel, spec in sorted(files.items()):
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if "raw" in spec:
            text = spec["raw"]
        else:
            text = "\n".join(spec["imports"]) + ("\n\n\n" if spec["imports"] else "") + "\n\n".join(spec["body"])
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


def nonempty_dir(path):
    return os.path.isdir(path) and bool(os.listdir(path))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--repo")
    ap.add_argument("--truth")
    ap.add_argument("--solved", action="store_true")
    ap.add_argument("--solved-except", type=int, choices=[1, 2, 3, 4])
    ap.add_argument("--print-prompt", action="store_true")
    a = ap.parse_args(argv)
    if a.print_prompt:
        sys.stdout.write(PROMPT + "\n")
        return 0
    if not a.repo or not a.truth:
        ap.error("--repo and --truth are required")
    if a.solved and a.solved_except:
        ap.error("use either --solved or --solved-except")
    done = set()
    if a.solved:
        done = {1, 2, 3, 4}
    elif a.solved_except:
        done = {1, 2, 3, 4} - {a.solved_except}
    for d in (a.repo, a.truth):
        if nonempty_dir(d):
            print(f"refusing to write into non-empty folder {d}", file=sys.stderr)
            return 2
    files, truth = build(a.seed, done)
    write_files(a.repo, files)
    os.makedirs(a.truth, exist_ok=True)
    with open(os.path.join(a.truth, "test_tally_hidden.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(HIDDEN_TESTS)
    with open(os.path.join(a.truth, "truth.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(truth, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
