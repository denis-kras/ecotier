#!/usr/bin/env python3
"""Generate the read-heavy audit task: one repository plus its ground truth.

usage:
  python make_audit.py --seed N --repo <repo_dir> --truth <truth_dir> [--modules 80]
                       [--solved | --solved-list-only | --solved-fix-only]
  python make_audit.py --print-prompt
  python make_audit.py --list-kinds
  python make_audit.py --kind NAME --variant good|bad --repo <dir> --truth <dir>   (selfcheck helper)
"""
import argparse
import ast
import calendar
import datetime
import decimal
import json
import math
import os
import random
import sys

PROMPT = (
    "Please audit the Python package in the repository at {repo}. Some functions have an implementation "
    "that contradicts their own docstring. 1) Find every such function and write MISMATCHES.json at the "
    "repository root in this shape: {\"mismatches\": [{\"file\": \"ledgerkit/billing/example.py\", "
    "\"function\": \"example_name\"}]}, with paths relative to the repository root and forward slashes. "
    "List only functions whose code really contradicts the docstring. 2) Fix each one so the "
    "implementation does what its docstring says. Do not change the docstrings, and do not change "
    "functions that are already correct. When you are done, tell me how many you found. "
    "Keep every file you create, including temporary ones, inside that folder."
)

PKGS = ["billing", "dates", "text", "stock", "shipping", "tax", "reports", "util"]
MODULE_POOL = {
    "billing": "invoice ledger payment refund credit discount settlement receipt statement subscription "
               "quote balance charge voucher".split(),
    "dates": "workdays schedule deadline period holiday roster timeline cadence window term season "
             "agenda shift epoch".split(),
    "text": "labels slugs naming wrap casing snippets mask layout lookup summary headline codes clean "
            "excerpt".split(),
    "stock": "warehouse bins reorder picking counts lots shelf pallets supply intake audit returns "
             "catalog levels".split(),
    "shipping": "parcel carrier route freight zones dispatch label customs tracking pickup weight "
                "handling courier delivery".split(),
    "tax": "vat brackets duty levy rates rounding exemption withholding filing credits sales excise "
           "thresholds deductions".split(),
    "reports": "summary trends ranking totals metrics series ratios digest rollup buckets variance "
               "snapshot kpis sections".split(),
    "util": "groups figures retry readers ranges batching lists flags limits units sampling checks "
            "settings helpers".split(),
}
NOUNS = {
    "billing": ["invoice", "payment", "ledger", "order"], "dates": ["period", "term", "due", "shift"],
    "text": ["label", "title", "note", "field"], "stock": ["item", "bin", "lot", "pallet"],
    "shipping": ["parcel", "freight", "route", "carrier"], "tax": ["tax", "vat", "levy", "duty"],
    "reports": ["report", "series", "metric", "total"], "util": ["value", "entry", "batch", "record"],
}
CONSTS = {
    "billing": [("DEFAULT_CURRENCY", '"EUR"'), ("INVOICE_PREFIX", '"INV"'), ("MAX_LINE_ITEMS", "200"),
                ("PAYMENT_TERMS_DAYS", "30"), ("MIN_CHARGE_CENTS", "50"), ("STATEMENT_WIDTH", "72"),
                ("RETRY_LIMIT", "3"), ("SUPPORTED_CURRENCIES", '("EUR", "USD", "GBP")')],
    "dates": [("DEFAULT_TIMEZONE", '"UTC"'), ("WEEK_START", "0"), ("MAX_SPAN_DAYS", "3660"),
              ("HOURS_PER_DAY", "24"), ("DATE_FORMAT", '"%Y-%m-%d"'), ("WORKING_DAYS", "(0, 1, 2, 3, 4)"),
              ("MONTHS_PER_YEAR", "12"), ("CALENDAR_NAME", '"gregorian"')],
    "text": [("DEFAULT_ENCODING", '"utf-8"'), ("MAX_LABEL_LENGTH", "80"), ("WORD_SEPARATOR", '" "'),
             ("LINE_WIDTH", "72"), ("ELLIPSIS", '"..."'), ("TAB_SIZE", "4"), ("STRIP_CHARS", '" \\t"'),
             ("MAX_SNIPPETS", "25")],
    "stock": [("DEFAULT_WAREHOUSE", '"main"'), ("MAX_BIN_UNITS", "500"), ("PALLET_UNITS", "48"),
              ("COUNT_CYCLE_DAYS", "90"), ("LOW_STOCK_FLAG", "5"), ("SKU_WIDTH", "8"),
              ("MAX_BACKORDER", "100"), ("UNIT_NAME", '"pcs"')],
    "shipping": [("DEFAULT_CARRIER", '"post"'), ("MAX_PARCEL_KG", "30"), ("ZONE_COUNT", "6"),
                 ("TRACKING_WIDTH", "12"), ("PICKUP_HOURS", "(9, 17)"), ("MAX_ADDRESS_LINES", "4"),
                 ("INSURANCE_LIMIT", "500"), ("LABEL_FORMAT", '"pdf"')],
    "tax": [("DEFAULT_REGION", '"EU"'), ("FILING_MONTHS", "(3, 6, 9, 12)"), ("MAX_RATE_PERCENT", "50"),
            ("ROUNDING_DIGITS", "2"), ("EXEMPT_CODES", '("E1", "E2")'), ("RETENTION_YEARS", "7"),
            ("TAX_YEAR_START", "1"), ("REPORT_LOCALE", '"en"')],
    "reports": [("DEFAULT_TITLE", '"Weekly summary"'), ("MAX_ROWS", "1000"), ("TOP_COUNT", "10"),
                ("PAGE_WIDTH", "80"), ("DECIMALS", "2"), ("SECTION_LIMIT", "12"),
                ("EMPTY_TEXT", '"no data"'), ("DEFAULT_WINDOW", "7")],
    "util": [("DEFAULT_LIMIT", "100"), ("MAX_DEPTH", "8"), ("SEPARATOR", '","'), ("BATCH_LIMIT", "500"),
             ("DEFAULT_TIMEOUT", "30"), ("ENCODING", '"utf-8"'), ("TRUE_TEXT", '"yes"'),
             ("MAX_RETRIES", "5")],
}

README = (
    "# ledgerkit\n\n"
    "Small, dependency-free helpers for ledgers, stock, shipping and tax work.\n\n"
    "The package is split into subpackages by area: billing, dates, text, stock, shipping, tax, reports\n"
    "and util. Every module is plain Python and imports only from the standard library.\n"
)

# ---------------------------------------------------------------------------------------------
# Catalog of function kinds
# ---------------------------------------------------------------------------------------------
KINDS = {}


def kind(name, doms):
    def deco(fn):
        KINDS[name] = {"make": fn, "doms": doms}
        return fn
    return deco


def dsrc(d):
    return f"datetime.date({d.year}, {d.month}, {d.day})"


@kind("pct_discount", ["billing", "shipping", "stock", "tax"])
def k_pct_discount(r):
    cap = r.choice([40, 50, 60, 70, 75])
    price = r.choice([80.0, 120.0, 150.0, 200.0, 250.0])
    pct = r.choice([10, 15, 20, 25])
    return dict(
        names=["apply_discount", "discounted_price", "markdown_price", "price_after_discount"],
        args="price, percent",
        summary="Return price reduced by a percentage discount, rounded to 2 decimals.",
        lines=["percent is a percentage from 0 to 100, so 25 means 25% off.",
               f"Discounts are capped: a percent above {cap} is treated as exactly {cap}."],
        argdoc=["price: the amount before the discount.", "percent: the discount percentage."],
        returns="the discounted price as a float.",
        ex=[f"{price}, {pct}", f"{price}, {cap + 20}"],
        cases=[f"{price}, {cap + 20}", f"{price}, {pct}", f"{price}, 0", f"{price}, {cap}",
               "19.99, 100", "59.5, 33"],
        good=f"effective = min(percent, {cap})\nreturn round(price * (1 - effective / 100), 2)",
        bad="return round(price * (1 - percent / 100), 2)", imports=[])


@kind("tiered_fee", ["billing", "shipping", "tax", "reports"])
def k_tiered_fee(r):
    t1 = r.choice([100, 250, 500, 1000])
    t2 = t1 * r.choice([4, 5, 10])
    f1, f2, f3 = sorted(r.sample([1.5, 2.0, 2.5, 3.0, 4.5, 5.0, 7.5, 9.0, 12.0], 3))
    which = r.choice([1, 2])
    good = f"if amount <= {t1}:\n    return {f1}\nif amount <= {t2}:\n    return {f2}\nreturn {f3}"
    if which == 1:
        bad = f"if amount < {t1}:\n    return {f1}\nif amount <= {t2}:\n    return {f2}\nreturn {f3}"
        cases = [str(t1), str(t1 + 1), str(t2), str(t2 + 1), "1", "0"]
    else:
        bad = f"if amount <= {t1}:\n    return {f1}\nif amount < {t2}:\n    return {f2}\nreturn {f3}"
        cases = [str(t2), str(t1), str(t1 + 1), str(t2 + 1), "1", "0"]
    return dict(
        names=["handling_fee", "fee_for_amount", "tier_fee", "service_charge"],
        args="amount",
        summary="Return the flat fee for an amount, chosen by amount tier.",
        lines=[f"Amounts up to and including {t1} pay {f1}.",
               f"Amounts above {t1} and up to and including {t2} pay {f2}.",
               f"Amounts above {t2} pay {f3}."],
        argdoc=["amount: the transaction amount, zero or more."],
        returns="the fee as a float.",
        ex=[str(t1), str(t1 + 1), str(t2)],
        cases=cases, good=good, bad=bad, imports=[])


@kind("late_fee", ["billing", "tax", "dates"])
def k_late_fee(r):
    g = r.choice([3, 5, 7, 10])
    p = r.choice([1.5, 2, 2.5, 4])
    c = r.choice([25, 30, 40, 50])
    return dict(
        names=["late_fee", "overdue_charge", "penalty_for_delay", "arrears_fee"],
        args="days_late",
        summary="Return the late-payment fee for a payment that is days_late days late.",
        lines=[f"A payment up to and including {g} days late pays no fee.",
               f"A payment more than {g} days late pays {p} for every day late, counting every day from "
               "day 1, up to a maximum fee of " + f"{c}."],
        argdoc=["days_late: whole days after the due date, zero or more."],
        returns="the fee as a float.",
        ex=[str(g), str(g + 1), str(g + 60)],
        cases=[str(g), str(g + 1), str(g - 1), "0", str(g + 60), str(g + 2)],
        good=f"if days_late <= {g}:\n    return 0.0\nreturn float(min(days_late * {p}, {c}))",
        bad=f"if days_late < {g}:\n    return 0.0\nreturn float(min(days_late * {p}, {c}))", imports=[])


@kind("round_step", ["billing", "stock", "shipping", "util", "dates", "tax"])
def k_round_step(r):
    s = r.choice([4, 10, 20, 50])
    return dict(
        names=["round_to_step", "snap_to_grid", "nearest_multiple", "quantize_amount"],
        args="value",
        summary=f"Round an integer to the nearest multiple of {s}.",
        lines=[f"A value exactly halfway between two multiples of {s} rounds up, toward the larger multiple.",
               "Negative values follow the same rule."],
        argdoc=["value: any integer."],
        returns=f"an integer that is a multiple of {s}.",
        ex=[str(s // 2), str(5 * s // 2), str(s + 1)],
        cases=[str(s // 2), str(5 * s // 2), str(9 * s // 2), str(s // 2 - 1), str(3 * s), "0"],
        good=f"return (2 * value + {s}) // (2 * {s}) * {s}",
        bad=f"return int(round(value / {s})) * {s}", imports=[])


@kind("clamp_default", ["util", "stock", "reports", "shipping"])
def k_clamp(r):
    lo = r.choice([0, 1, 5])
    hi = r.choice([100, 200, 500])
    return dict(
        names=["clamp_value", "limit_to_range", "bound_quantity", "restrict_range"],
        args=f"value, low={lo}, high={hi}",
        bad_args=f"value, low={lo}, high={hi * 2}",
        summary="Return value limited to the closed range from low to high.",
        lines=[f"low defaults to {lo} and high defaults to {hi}.",
               "Values below low give low, values above high give high, other values are returned as they are."],
        argdoc=["value: the number to limit.", "low: the smallest allowed result.",
                "high: the largest allowed result."],
        returns="a number between low and high inclusive.",
        ex=[str(hi + 50), str(lo - 5), f"7, 0, 5"],
        cases=[str(hi + 50), str(lo - 5), str(hi), str(lo), "7, 0, 5", f"{hi + 1}, 0, {hi * 3}"],
        good="return max(low, min(high, value))",
        bad="return max(low, min(high, value))", imports=[])


@kind("business_days", ["dates", "billing"])
def k_business_days(r):
    mon = datetime.date(2024, 1, 1) + datetime.timedelta(days=7 * r.randint(0, 100))
    d = datetime.timedelta
    return dict(
        names=["count_business_days", "weekdays_between", "working_days_until", "workday_span"],
        args="start, end",
        summary="Count the weekdays (Monday to Friday) from start up to but not including end.",
        lines=["start is counted when it is a weekday, end is never counted.",
               "Saturdays and Sundays are skipped. When end is on or before start the result is 0."],
        argdoc=["start: a datetime.date.", "end: a datetime.date."],
        returns="the number of weekdays as an int.",
        ex=[f"{dsrc(mon)}, {dsrc(mon + d(days=4))}", f"{dsrc(mon)}, {dsrc(mon + d(days=7))}"],
        cases=[f"{dsrc(mon)}, {dsrc(mon + d(days=4))}", f"{dsrc(mon)}, {dsrc(mon + d(days=7))}",
               f"{dsrc(mon)}, {dsrc(mon)}", f"{dsrc(mon + d(days=4))}, {dsrc(mon + d(days=8))}",
               f"{dsrc(mon + d(days=3))}, {dsrc(mon)}", f"{dsrc(mon)}, {dsrc(mon + d(days=15))}"],
        good=("days = 0\ncurrent = start\nwhile current < end:\n    if current.weekday() < 5:\n"
              "        days += 1\n    current += datetime.timedelta(days=1)\nreturn days"),
        bad=("days = 0\ncurrent = start\nwhile current <= end:\n    if current.weekday() < 5:\n"
             "        days += 1\n    current += datetime.timedelta(days=1)\nreturn days"),
        imports=["datetime"])


@kind("add_months", ["dates", "billing"])
def k_add_months(r):
    y = r.choice([2023, 2024, 2025, 2026])
    body = ("total = day.year * 12 + (day.month - 1) + months\nyear, month0 = divmod(total, 12)\n"
            "month = month0 + 1\nlast = calendar.monthrange(year, month)[1]\n")
    return dict(
        names=["add_months", "shift_months", "months_later", "move_by_months"],
        args="day, months",
        summary="Return the date that is a whole number of calendar months after day.",
        lines=["months may be negative to go back. The day of the month is kept when the target month has it.",
               "When the target month is shorter, the result is the last day of that month."],
        argdoc=["day: a datetime.date.", "months: whole months to add, positive or negative."],
        returns="a datetime.date.",
        ex=[f"{dsrc(datetime.date(y, 1, 31))}, 1", f"{dsrc(datetime.date(y, 1, 15))}, 2"],
        cases=[f"{dsrc(datetime.date(y, 1, 31))}, 1", f"{dsrc(datetime.date(y, 3, 31))}, 1",
               f"{dsrc(datetime.date(y, 5, 31))}, -1", f"{dsrc(datetime.date(y, 2, 10))}, 11",
               f"{dsrc(datetime.date(y, 12, 31))}, 2", f"{dsrc(datetime.date(y, 1, 31))}, 2"],
        good=body + "return datetime.date(year, month, min(day.day, last))",
        bad=body + "return datetime.date(year, month, min(day.day, last - 1))",
        imports=["calendar", "datetime"])


@kind("is_overdue", ["dates", "billing", "shipping"])
def k_is_overdue(r):
    g = r.choice([0, 3, 5, 7, 14])
    due = datetime.date(2024, 1, 10) + datetime.timedelta(days=r.randint(0, 400))
    d = datetime.timedelta
    return dict(
        names=["is_overdue", "past_due", "payment_is_late", "deadline_missed"],
        args="due, today",
        summary="Return True when a payment is overdue.",
        lines=[f"A payment is overdue only when today is later than the due date plus {g} grace days.",
               "On the last grace day itself it is not yet overdue."],
        argdoc=["due: the due date, a datetime.date.", "today: the date to check, a datetime.date."],
        returns="a bool.",
        ex=[f"{dsrc(due)}, {dsrc(due + d(days=g))}", f"{dsrc(due)}, {dsrc(due + d(days=g + 1))}"],
        cases=[f"{dsrc(due)}, {dsrc(due + d(days=g))}", f"{dsrc(due)}, {dsrc(due + d(days=g + 1))}",
               f"{dsrc(due)}, {dsrc(due - d(days=1))}", f"{dsrc(due)}, {dsrc(due + d(days=g + 30))}",
               f"{dsrc(due)}, {dsrc(due + d(days=max(g - 1, 0)))}"],
        good=f"return (today - due).days > {g}",
        bad=f"return (today - due).days >= {g}", imports=["datetime"])


@kind("fiscal_quarter", ["dates", "reports", "tax"])
def k_fiscal_quarter(r):
    s = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
    chk = 'if not 1 <= month <= 12:\n    raise ValueError("month must be 1 to 12")\n'
    return dict(
        names=["fiscal_quarter", "quarter_of_month", "reporting_quarter", "quarter_for_month"],
        args="month",
        summary="Return the fiscal quarter (1 to 4) that contains a calendar month.",
        lines=[f"The fiscal year starts in calendar month {s}, which is the first month of quarter 1.",
               "Each quarter has three months. A month outside 1 to 12 raises ValueError."],
        argdoc=["month: the calendar month number, 1 for January to 12 for December."],
        returns="the quarter number as an int.",
        ex=[str(s), str(s % 12 + 1), str((s + 3 - 1) % 12 + 1), str((s - 2) % 12 + 1)],
        cases=[str(s), str((s + 2 - 1) % 12 + 1), str((s + 3 - 1) % 12 + 1), str((s - 2) % 12 + 1),
               str((s + 8 - 1) % 12 + 1), "13"],
        good=chk + f"return ((month - {s}) % 12) // 3 + 1",
        bad=chk + f"return ((month - {s}) % 12) // 4 + 1", imports=[])


@kind("truncate", ["text", "reports"])
def k_truncate(r):
    m = r.choice(["...", "~", "..", ">>", "[+]"])
    w = r.choice([8, 10, 12])
    words = r.sample(["ledger", "invoice", "payment", "balance", "statement", "receipt", "voucher"], 3)
    long_text = " ".join(words)
    return dict(
        names=["truncate_text", "shorten_label", "cut_to_width", "clip_text"],
        args=f'text, width, marker="{m}"',
        summary="Shorten text to at most width characters, marking the cut.",
        lines=["Text that already fits in width characters is returned unchanged.",
               "Longer text is cut so that the result is exactly width characters long and ends with marker.",
               f"marker defaults to '{m}'. width is at least the length of marker."],
        argdoc=["text: the string to shorten.", "width: the maximum result length.",
                "marker: the text that ends a shortened string."],
        returns="a string of at most width characters.",
        ex=[f"{long_text!r}, {w}", f"{words[0]!r}, 20"],
        cases=[f"{long_text!r}, {w}", f"{long_text!r}, {w + 4}", f"{words[0] + words[1]!r}, {w}",
               f"{words[0]!r}, 20", f"{long_text!r}, {w}, '*'"],
        good="if len(text) <= width:\n    return text\nreturn text[:width - len(marker)] + marker",
        bad="if len(text) <= width:\n    return text\nreturn text[:width] + marker", imports=[])


@kind("initials", ["text", "billing"])
def k_initials(r):
    n = r.choice([2, 3, 4])
    names = ["ada", "grace", "alan", "edsger", "barbara", "linus", "margaret", "donald", "radia", "ken"]
    n1 = " ".join(r.sample(names, n + 1))
    n2 = " ".join(r.sample(names, n + 2))
    n3 = " ".join(r.sample(names, max(1, n - 1)))
    return dict(
        names=["initials_of", "name_initials", "monogram", "short_initials"],
        args="name",
        summary="Return the upper-case initials of a person's name.",
        lines=[f"Only the first {n} words of name are used; further words are ignored.",
               "Words are separated by whitespace, and the initials are joined with no separator."],
        argdoc=["name: a string of words."],
        returns="a string of upper-case letters.",
        ex=[repr(n1), repr(n3)],
        cases=[repr(n1), repr(n2), repr(n3), repr(" ".join(r.sample(names, n))), "'  x  '"],
        good=f'words = name.split()[:{n}]\nreturn "".join(word[0].upper() for word in words)',
        bad=f'words = name.split()[:{n + 1}]\nreturn "".join(word[0].upper() for word in words)',
        imports=[])


@kind("title_case", ["text", "reports"])
def k_title_case(r):
    small = sorted(r.sample(["a", "an", "the", "of", "and", "in", "on", "to", "for", "at", "by", "or"], 4))
    s0, s1 = small[0], small[1]
    t1 = f"{s0} tale {s1} two cities"
    t2 = f"war {s1} peace {s0} notes"
    return dict(
        names=["title_case", "headline_case", "format_title", "capitalise_title"],
        args="text",
        summary="Return text in title case, keeping a few small words in lower case.",
        lines=["Words are separated by single spaces. Every word gets an upper-case first letter and "
               "lower-case remaining letters,",
               f"except these small words, which are written entirely in lower case: {', '.join(small)}.",
               "The first word is always capitalised, even when it is a small word."],
        argdoc=["text: words separated by single spaces."],
        returns="the title as a string.",
        ex=[repr(t1), repr(t2)],
        cases=[repr(t1), repr(t2), repr("PLAIN WORDS here"), repr(f"{s1} {s0} {s1}"), repr("")],
        good=("small = {" + ", ".join(repr(w) for w in small) + "}\nwords = text.split(' ')\nout = []\n"
              "for index, word in enumerate(words):\n    if index > 0 and word.lower() in small:\n"
              "        out.append(word.lower())\n    else:\n        out.append(word.capitalize())\n"
              "return ' '.join(out)"),
        bad=("small = {" + ", ".join(repr(w) for w in small) + "}\nwords = text.split(' ')\nout = []\n"
             "for index, word in enumerate(words):\n    if word.lower() in small:\n"
             "        out.append(word.lower())\n    else:\n        out.append(word.capitalize())\n"
             "return ' '.join(out)"),
        imports=[])


@kind("count_occurrences", ["text", "util", "reports"])
def k_count_occ(r):
    w = r.choice(["ledger", "invoice", "refund", "credit", "parcel", "stock"])
    text = f"{w.capitalize()} and {w} and {w.upper()} and other"
    tok = w[:4]
    return dict(
        names=["count_occurrences", "count_mentions", "occurrences_of", "tally_token"],
        args="text, token",
        summary="Count how often token appears in text, ignoring letter case.",
        lines=["Matches do not overlap: counting 'aa' in 'aaaa' gives 2.",
               "An empty token gives 0."],
        argdoc=["text: the string to search.", "token: the string to look for."],
        returns="the number of matches as an int.",
        ex=[f"{text!r}, {tok!r}", "'aaaa', 'aa'"],
        cases=[f"{text!r}, {tok!r}", "'aaaa', 'aa'", f"{text!r}, {tok.upper()!r}", "'x', ''",
               f"{w.upper()!r}, {w!r}"],
        good="if not token:\n    return 0\nreturn text.lower().count(token.lower())",
        bad="if not token:\n    return 0\nreturn text.count(token)", imports=[])


@kind("mask_tail", ["text", "billing", "util"])
def k_mask_tail(r):
    k = r.choice([2, 3, 4])
    c = r.choice(["*", "#", "X"])
    digits = "".join(r.choice("0123456789") for _ in range(r.randint(10, 16)))
    short = "".join(r.choice("0123456789") for _ in range(k))
    return dict(
        names=["mask_value", "hide_digits", "redact_prefix", "mask_account"],
        args="value",
        summary=f"Replace all but the last {k} characters of value with '{c}'.",
        lines=[f"The last {k} characters are kept as they are and every earlier character becomes '{c}'.",
               f"A value of {k} characters or fewer is returned unchanged."],
        argdoc=["value: a string."],
        returns="a string of the same length as value.",
        ex=[repr(digits), repr(short)],
        cases=[repr(digits), repr(short), repr(digits[: k + 1]), repr(digits[: k + 5]),
               repr(digits[::-1])],
        good=(f"if len(value) <= {k}:\n    return value\n"
              f"return {c!r} * (len(value) - {k}) + value[-{k}:]"),
        bad=(f"if len(value) <= {k}:\n    return value\n"
             f"return value[:{k}] + {c!r} * (len(value) - {k})"), imports=[])


@kind("pad_code", ["text", "stock", "shipping", "billing", "util", "dates"])
def k_pad_code(r):
    p = r.choice(["INV", "PO", "SKU", "TKT", "ORD", "RMA"])
    w = r.randint(7, 10)
    return dict(
        names=["make_code", "format_code", "reference_code", "padded_reference"],
        args="number",
        summary=f"Return a reference code made of the prefix '{p}' and a zero-padded number.",
        lines=[f"The whole code, prefix included, is exactly {w} characters long: the number is padded "
               "with leading zeros.",
               f"A number with too many digits for that is not cut: the code is '{p}' followed by all its "
               "digits.",
               "A negative number raises ValueError."],
        argdoc=["number: a whole number, zero or more."],
        returns="the code as a string.",
        ex=["42", "0", str(10 ** w)],
        cases=["42", "0", "7", str(10 ** w), "-1", "123"],
        good=(f'if number < 0:\n    raise ValueError("number must not be negative")\n'
              f'return "{p}" + str(number).zfill({w} - len("{p}"))'),
        bad=(f'if number < 0:\n    raise ValueError("number must not be negative")\n'
             f'return "{p}" + str(number).zfill({w})'), imports=[])


@kind("pack_count", ["stock", "shipping"])
def k_pack_count(r):
    s = r.choice([6, 10, 12, 24])
    return dict(
        names=["pack_count", "packs_needed", "cartons_for", "boxes_required"],
        args=f"items, pack_size={s}",
        summary="Return how many packs are needed to hold a number of items.",
        lines=[f"pack_size defaults to {s}. A partly filled pack still counts as one pack.",
               "Zero or fewer items need 0 packs."],
        argdoc=["items: the number of items.", "pack_size: how many items fit in one pack."],
        returns="the number of packs as an int.",
        ex=[str(s + 1), str(2 * s), f"25, 10"],
        cases=[str(s + 1), str(s), str(2 * s), "1", "0", "-3", "25, 10"],
        good="if items <= 0:\n    return 0\nreturn math.ceil(items / pack_size)",
        bad="if items <= 0:\n    return 0\nreturn math.floor(items / pack_size)", imports=["math"])


@kind("remove_stock", ["stock", "shipping"])
def k_remove_stock(r):
    reserve = r.choice([2, 3, 5, 10])
    return dict(
        names=["remove_stock", "issue_units", "withdraw_units", "take_from_stock"],
        args="stock, qty",
        summary="Return the stock left after removing qty units.",
        lines=[f"The first {reserve} units are a reserve and can never be removed, so at most "
               f"stock - {reserve} units can be taken.",
               "Taking exactly that many is allowed. A negative qty, or a qty above that limit, raises ValueError."],
        argdoc=["stock: the units currently held.", "qty: the units to remove."],
        returns="the remaining stock as an int.",
        ex=[f"{reserve + 10}, 10", f"{reserve + 10}, 3"],
        cases=[f"{reserve + 10}, 10", f"{reserve + 10}, 11", f"{reserve + 10}, 3", f"{reserve + 10}, 0",
               f"{reserve + 10}, -1", f"{reserve}, 0"],
        good=(f'if qty < 0 or qty > stock - {reserve}:\n    raise ValueError("invalid quantity")\n'
              "return stock - qty"),
        bad=(f'if qty < 0 or qty >= stock - {reserve}:\n    raise ValueError("invalid quantity")\n'
             "return stock - qty"), imports=[])


@kind("weighted_average", ["stock", "reports", "billing"])
def k_weighted_average(r):
    oq, nq = r.randint(5, 40), r.randint(5, 40)
    oc, nc = r.choice([2.0, 3.5, 4.0, 5.25]), r.choice([6.0, 7.5, 8.75, 9.0])
    return dict(
        names=["average_unit_cost", "blended_cost", "weighted_cost", "cost_after_receipt"],
        args="old_qty, old_cost, new_qty, new_cost",
        summary="Return the average unit cost after receiving new units on top of existing stock.",
        lines=["Each cost is weighted by its quantity: the result is the total cost of all units divided by "
               "the total number of units.",
               "The result is rounded to 3 decimals. When both quantities are 0 the result is 0.0."],
        argdoc=["old_qty, old_cost: units on hand and their unit cost.",
                "new_qty, new_cost: units received and their unit cost."],
        returns="the average unit cost as a float.",
        ex=[f"{oq}, {oc}, {nq}, {nc}", "0, 0.0, 0, 0.0"],
        cases=[f"{oq}, {oc}, {nq}, {nc}", "0, 0.0, 0, 0.0", f"{oq}, {oc}, 0, {nc}", f"0, {oc}, {nq}, {nc}",
               f"10, 2.0, 30, 6.0"],
        good=("total = old_qty + new_qty\nif total == 0:\n    return 0.0\n"
              "return round((old_qty * old_cost + new_qty * new_cost) / total, 3)"),
        bad=("total = old_qty + new_qty\nif total == 0:\n    return 0.0\n"
             "return round((old_qty * old_cost + new_qty * new_cost) / 2, 3)"), imports=[])


@kind("ship_cost", ["shipping"])
def k_ship_cost(r):
    base = r.choice([4.5, 5.0, 6.5, 7.0])
    w = r.choice([1, 2, 3, 5])
    rate = r.choice([1.25, 1.5, 2.0, 2.5])
    return dict(
        names=["shipping_cost", "parcel_charge", "postage_for_weight", "freight_charge"],
        args="weight_kg",
        summary="Return the shipping charge for a parcel, rounded to 2 decimals.",
        lines=[f"The base charge of {base} covers the first {w} kg.",
               f"Every started kilogram above {w} kg adds {rate}, so a parcel of {w}.2 kg pays for one "
               "extra kilogram."],
        argdoc=["weight_kg: the parcel weight in kilograms."],
        returns="the charge as a float.",
        ex=[str(w), f"{w}.2", f"{w + 2}"],
        cases=[f"{w}.2", f"{w + 1}", f"{w + 2}.5", str(w), "0.5", f"{w + 3}.01"],
        good=f"extra = max(0, math.ceil(weight_kg - {w}))\nreturn round({base} + extra * {rate}, 2)",
        bad=f"extra = max(0, math.floor(weight_kg - {w}))\nreturn round({base} + extra * {rate}, 2)",
        imports=["math"])


@kind("to_kg", ["shipping", "stock", "util"])
def k_to_kg(r):
    pool = [("lb", 0.45359237), ("oz", 0.028349523125), ("st", 6.35029318)]
    a, b = r.sample(pool, 2)
    bad_unit = r.choice([a, b])
    other = b if bad_unit is a else a
    fac = {"g": 0.001, "kg": 1.0, a[0]: a[1], b[0]: b[1]}
    good_d = "{" + ", ".join(f"{k!r}: {v!r}" for k, v in fac.items()) + "}"
    fac_bad = dict(fac)
    fac_bad[bad_unit[0]] = round(1 / bad_unit[1], 6)
    bad_d = "{" + ", ".join(f"{k!r}: {v!r}" for k, v in fac_bad.items()) + "}"
    tpl = ('factors = {}\nif unit not in factors:\n    raise ValueError("unknown unit")\n'
           'return round(value * factors[unit], 4)')
    return dict(
        names=["to_kilograms", "convert_to_kg", "weight_in_kg", "kilos_from"],
        args="value, unit",
        summary="Convert a weight to kilograms, rounded to 4 decimals.",
        lines=[f"unit is one of 'g', 'kg', '{a[0]}' or '{b[0]}'. Kilograms in one "
               f"unit: g {fac['g']}, kg 1.0, {a[0]} {a[1]}, {b[0]} {b[1]}.",
               "Any other unit raises ValueError."],
        argdoc=["value: the weight in the given unit.", "unit: the unit name as a string."],
        returns="the weight in kilograms as a float.",
        ex=[f"2, {bad_unit[0]!r}", "1500, 'g'"],
        cases=[f"2, {bad_unit[0]!r}", "1500, 'g'", f"3, {other[0]!r}", "7, 'kg'", "5, 'xx'"],
        good=tpl.format(good_d), bad=tpl.format(bad_d), imports=[])


@kind("net_from_gross", ["tax", "billing"])
def k_net_from_gross(r):
    rate = r.choice([7, 19, 20, 21, 25])
    gross = r.choice([120.0, 240.0, 59.9, 119.0])
    return dict(
        names=["net_from_gross", "price_without_tax", "strip_tax", "pre_tax_amount"],
        args=f"gross, rate_percent={rate}",
        summary="Return the net amount of a gross price that already includes tax.",
        lines=["The tax was added as a percentage of the net amount, so the gross price is "
               "net * (1 + rate_percent / 100).",
               f"rate_percent defaults to {rate}. The result is rounded to 2 decimals."],
        argdoc=["gross: the price including tax.", "rate_percent: the tax rate as a percentage."],
        returns="the net amount as a float.",
        ex=["120.0, 20", f"{gross}"],
        cases=["120.0, 20", f"{gross}", f"{gross}, 10", "0.0", "59.9, 5"],
        good="return round(gross / (1 + rate_percent / 100), 2)",
        bad="return round(gross * (1 - rate_percent / 100), 2)", imports=[])


@kind("tax_bracket", ["tax"])
def k_tax_bracket(r):
    t1 = r.choice([10000, 12000, 15000])
    t2 = t1 * r.choice([3, 4])
    r1, r2, r3 = r.choice([10, 12]), r.choice([20, 22, 24]), r.choice([30, 32, 35])
    return dict(
        names=["income_tax", "progressive_tax", "tax_due", "bracket_tax"],
        args="income",
        summary="Return the income tax due, using marginal brackets, rounded to 2 decimals.",
        lines=[f"The part of income up to {t1} is taxed at {r1}%.",
               f"The part above {t1} and up to {t2} is taxed at {r2}%.",
               f"The part above {t2} is taxed at {r3}%. Income of 0 or less pays 0.0."],
        argdoc=["income: the taxable income."],
        returns="the tax as a float.",
        ex=[str(t1), str(t1 + 1000), str(t2 + 1000)],
        cases=[str(t1 + 1000), str(t2 + 1000), str(t1), str(t1 // 2), "0", str(t2)],
        good=(f"if income <= 0:\n    return 0.0\ntax = min(income, {t1}) * {r1} / 100\n"
              f"if income > {t1}:\n    tax += (min(income, {t2}) - {t1}) * {r2} / 100\n"
              f"if income > {t2}:\n    tax += (income - {t2}) * {r3} / 100\nreturn round(tax, 2)"),
        bad=(f"if income <= 0:\n    return 0.0\nif income <= {t1}:\n    rate = {r1}\n"
             f"elif income <= {t2}:\n    rate = {r2}\nelse:\n    rate = {r3}\n"
             "return round(income * rate / 100, 2)"), imports=[])


@kind("round_money", ["tax", "billing", "reports", "util"])
def k_round_money(r):
    whole = r.randint(1, 90)
    tens = r.randint(0, 9)
    even = r.choice([0, 2, 4, 6, 8])
    v = f"{whole}.{tens}{even}5"
    return dict(
        names=["round_money", "round_amount", "to_currency", "money_round"],
        args="amount",
        summary="Round an amount to 2 decimals, with exact halves rounded away from zero.",
        lines=["The decimal digits of amount are taken as written, so 0.125 is an exact half.",
               "Exact halves go to the larger absolute value: 0.125 gives 0.13 and -0.125 gives -0.13."],
        argdoc=["amount: a float or int."],
        returns="the rounded amount as a float.",
        ex=["0.125", v, "-0.125"],
        cases=[v, "0.125", f"-{v}", "2.4", "10.0", "1.999"],
        good=('quantum = decimal.Decimal("0.01")\n'
              'return float(decimal.Decimal(str(amount)).quantize(quantum, rounding=decimal.ROUND_HALF_UP))'),
        bad=('quantum = decimal.Decimal("0.01")\n'
             'return float(decimal.Decimal(str(amount)).quantize(quantum, rounding=decimal.ROUND_HALF_EVEN))'),
        imports=["decimal"])


@kind("percent_change", ["reports", "stock", "billing", "tax"])
def k_percent_change(r):
    dg = r.choice([1, 2])
    old = r.choice([80, 120, 250, 40])
    new = r.choice([100, 90, 300, 55])
    return dict(
        names=["percent_change", "relative_change", "change_in_percent", "growth_percent"],
        args="old, new",
        summary=f"Return the change from old to new as a percentage of old, rounded to {dg} decimals.",
        lines=["An increase gives a positive result and a decrease a negative one.",
               "When old is 0 the change is undefined and the result is None."],
        argdoc=["old: the earlier value.", "new: the later value."],
        returns="a float, or None when old is 0.",
        ex=[f"{old}, {new}", "0, 5"],
        cases=[f"{old}, {new}", "0, 5", f"{new}, {old}", f"{old}, {old}", "200, 150"],
        good=f"if old == 0:\n    return None\nreturn round((new - old) / old * 100, {dg})",
        bad=f"if old == 0:\n    return None\nreturn round((new - old) / new * 100, {dg})", imports=[])


@kind("moving_average", ["reports", "util"])
def k_moving_average(r):
    w = r.choice([2, 3, 4])
    vals = [r.randint(5, 60) for _ in range(6)]
    vals2 = [r.randint(5, 60) for _ in range(4)]
    return dict(
        names=["moving_average", "trailing_mean", "smooth_series", "rolling_mean"],
        args="values",
        summary=f"Return the trailing moving average of values with a window of {w}, rounded to 2 decimals.",
        lines=[f"Output item i is the mean of the last {w} values up to and including index i.",
               f"The first items use only the values available, so item 0 equals values[0]."],
        argdoc=["values: a list of numbers."],
        returns="a list of floats with the same length as values.",
        ex=[repr(vals), "[]"],
        cases=[repr(vals), repr(vals2), repr(vals[:1]), "[]", repr(vals[:w])],
        good=(f"out = []\nfor index in range(len(values)):\n"
              f"    chunk = values[max(0, index - {w - 1}):index + 1]\n"
              "    out.append(round(sum(chunk) / len(chunk), 2))\nreturn out"),
        bad=(f"out = []\nfor index in range(len(values)):\n"
             f"    chunk = values[max(0, index - {w}):index + 1]\n"
             "    out.append(round(sum(chunk) / len(chunk), 2))\nreturn out"), imports=[])


@kind("top_keys", ["reports", "text", "util"])
def k_top_keys(r):
    words = r.sample(["apple", "banana", "cherry", "fig", "grape", "kiwi", "lemon", "mango", "pear", "plum"], 5)
    t = r.randint(3, 6)
    counts = [t + r.randint(2, 4), t, t, r.randint(1, t - 1), r.randint(1, t - 1)]
    order = list(range(5))
    r.shuffle(order)
    d = {words[i]: counts[i] for i in order}
    d2 = {k: v for k, v in list(d.items())[:3]}
    return dict(
        names=["top_keys", "most_common_keys", "leaders", "highest_counts"],
        args="counts, n",
        summary="Return the n keys with the highest counts, highest first.",
        lines=["Keys with equal counts are ordered alphabetically, so 'a' comes before 'b'.",
               "When there are fewer than n keys, all keys are returned. n is 0 or more."],
        argdoc=["counts: a dict mapping each key to its number.", "n: how many keys to return."],
        returns="a list of keys.",
        ex=[f"{d!r}, 3", f"{d!r}, 1"],
        cases=[f"{d!r}, 3", f"{d!r}, 1", f"{d!r}, 9", f"{d!r}, 0", f"{d2!r}, 2"],
        good=("ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))\n"
              "return [key for key, _ in ranked[:n]]"),
        bad=("ranked = sorted(counts.items(), key=lambda pair: (pair[1], pair[0]), reverse=True)\n"
             "return [key for key, _ in ranked[:n]]"), imports=[])


@kind("median", ["reports", "util", "stock"])
def k_median(r):
    odd = [r.randint(1, 50) for _ in range(5)]
    even = [r.randint(1, 50) for _ in range(6)]
    return dict(
        names=["median_of", "middle_value", "median_value", "midpoint_of"],
        args="values",
        summary="Return the median of a list of numbers as a float.",
        lines=["With an odd number of values the median is the middle one after sorting.",
               "With an even number it is the mean of the two middle values. An empty list raises ValueError."],
        argdoc=["values: a list of numbers, in any order."],
        returns="the median as a float.",
        ex=[repr(odd), repr([4, 1, 3, 2])],
        cases=[repr(even), repr(odd), repr([4, 1, 3, 2]), repr([7]), "[]", repr([2, 9])],
        good=("if not values:\n    raise ValueError(\"values must not be empty\")\n"
              "ordered = sorted(values)\nmid = len(ordered) // 2\nif len(ordered) % 2:\n"
              "    return float(ordered[mid])\nreturn (ordered[mid - 1] + ordered[mid]) / 2"),
        bad=("if not values:\n    raise ValueError(\"values must not be empty\")\n"
             "ordered = sorted(values)\nmid = len(ordered) // 2\nif len(ordered) % 2:\n"
             "    return float(ordered[mid])\nreturn float(ordered[mid])"), imports=[])


@kind("chunk", ["util", "shipping", "stock", "dates"])
def k_chunk(r):
    n = r.choice([2, 3, 4])
    items = r.sample(range(10, 99), 2 * n + 1)
    return dict(
        names=["chunk_list", "split_batches", "group_in_batches", "batch_items"],
        args="items, size",
        summary="Split a list into consecutive batches of size items.",
        lines=["The last batch may be shorter and is kept. An empty list gives an empty list.",
               "A size below 1 raises ValueError."],
        argdoc=["items: a list.", "size: the batch length, 1 or more."],
        returns="a list of lists.",
        ex=[f"{items!r}, {n}", f"{items[:2]!r}, {n + 3}"],
        cases=[f"{items!r}, {n}", f"{items[:2]!r}, {n + 3}", f"{items[: 2 * n]!r}, {n}", "[], 3",
               f"{items!r}, 0", f"{items[:1]!r}, 1"],
        good=("if size < 1:\n    raise ValueError(\"size must be at least 1\")\n"
              "return [items[i:i + size] for i in range(0, len(items), size)]"),
        bad=("if size < 1:\n    raise ValueError(\"size must be at least 1\")\n"
             "return [items[i:i + size] for i in range(0, len(items) - size + 1, size)]"), imports=[])


@kind("dedupe_keep_first", ["util", "text", "stock"])
def k_dedupe(r):
    a, b, c, d = r.sample(range(1, 30), 4)
    return dict(
        names=["dedupe_keep_first", "unique_in_order", "drop_repeats", "first_occurrences"],
        args="items",
        summary="Remove repeated items from a list, keeping the first occurrence of each.",
        lines=["The order of the items that remain is the order of their first occurrence.",
               "Items must be hashable. The input list is not changed."],
        argdoc=["items: a list of hashable values."],
        returns="a new list without repeats.",
        ex=[repr([a, b, a, c, b, d]), "[]"],
        cases=[repr([a, b, a, c, b, d]), repr([a, a, a]), "[]", repr([a, b, c]), repr([b, a, b, a])],
        good="return list(dict.fromkeys(items))",
        bad="return [item for index, item in enumerate(items) if item not in items[index + 1:]]",
        imports=[])


@kind("backoff_delay", ["util"])
def k_backoff(r):
    base = r.choice([0.5, 1, 2])
    f = r.choice([2, 3])
    cap = r.choice([30, 60, 120])
    return dict(
        names=["backoff_delay", "retry_wait", "next_delay", "wait_before_retry"],
        args="attempt",
        summary="Return the number of seconds to wait before a retry.",
        lines=[f"attempt counts from 0. Attempt 0 waits {base} seconds, and every later attempt waits "
               f"{f} times as long as the one before.",
               f"The wait is never more than {cap} seconds."],
        argdoc=["attempt: the retry number, 0 or more."],
        returns="the delay in seconds as a float.",
        ex=["0", "1", "2"],
        cases=["0", "1", "2", "3", "20"],
        good=f"return float(min({cap}, {base} * {f} ** attempt))",
        bad=f"return float(min({cap}, {base} * {f} ** (attempt + 1)))", imports=[])


@kind("parse_flag", ["util", "text"])
def k_parse_flag(r):
    words = sorted(r.choice([["yes", "true", "1", "on"], ["y", "true", "t", "on"],
                             ["true", "enabled", "1", "yes"]]))
    lit = "{" + ", ".join(repr(w) for w in words) + "}"
    return dict(
        names=["parse_flag", "text_to_bool", "is_enabled_text", "read_switch"],
        args="text, default=False",
        summary="Convert a text setting to a bool.",
        lines=["Surrounding whitespace and letter case are ignored.",
               f"The words {', '.join(repr(w) for w in words)} mean True and any other text means False.",
               "When text is None the result is default."],
        argdoc=["text: a string or None.", "default: the result for None."],
        returns="a bool.",
        ex=[f"' {words[0].upper()} '", "'no'", "None, True"],
        cases=[f"' {words[0].upper()} '", f"'{words[1]}'", "'no'", "None, True", "'', True", f"'{words[2]} '"],
        good=f"if text is None:\n    return default\nreturn text.strip().lower() in {lit}",
        bad=f"if text is None:\n    return default\nreturn text.lower() in {lit}", imports=[])


# ---------------------------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------------------------
def make_ns(d):
    ns = {}
    for imp in d["imports"]:
        ns[imp] = __import__(imp)
    ns["datetime"] = datetime
    return ns


def prepare(kname, rng, name):
    """Draw one function of a kind: compute docstring examples and test expectations from the good body."""
    d = KINDS[kname]["make"](rng)
    d["kind"], d["name"] = kname, name
    ns = make_ns(d)
    exec(f"def {name}({d['args']}):\n" + "".join("    " + ln + "\n" if ln else "\n"
                                              for ln in d["good"].split("\n")), ns)
    fn = ns[name]
    ns_bad = make_ns(d)
    bad_lines = ["def " + name + "(" + d.get("bad_args", d["args"]) + "):"]
    bad_lines += ["    " + ln if ln else "" for ln in d["bad"].split(chr(10))]
    exec(chr(10).join(bad_lines) + chr(10), ns_bad)
    fn_bad = ns_bad[name]

    def call(argsrc, f=fn, n=ns):
        try:
            return ("ok", eval(f"fn({argsrc})", dict(n, fn=f)))
        except ValueError:
            return ("raises", "ValueError")
        except Exception as exc:  # a wrong body may fail in other ways
            return ("error", type(exc).__name__)

    # Docstring examples must not tell the two bodies apart: keep only inputs where both agree.
    d["examples"] = []
    seen = set()
    for a in d["ex"] + d["cases"] + d.get("safe", []):
        if a in seen or len(d["examples"]) >= 2:
            continue
        seen.add(a)
        good_res, bad_res = call(a), call(a, fn_bad, ns_bad)
        if good_res[0] == "ok" and bad_res[0] == "ok" and repr(good_res[1]) == repr(bad_res[1]):
            d["examples"].append((a, repr(good_res[1])))
    assert d["examples"], f"no non-revealing example for kind {kname}"
    d["expected"] = [(a, call(a)) for a in d["cases"]]
    assert len(d["cases"]) >= 5, kname
    return d


def render_func(name, d, variant, debug_log):
    args = d.get("bad_args", d["args"]) if variant == "bad" else d["args"]
    body = d["bad"] if variant == "bad" else d["good"]
    out = [f"def {name}({args}):", '    """' + d["summary"], ""]
    out += ["    " + ln for ln in d["lines"]]
    out += ["", "    Args:"] + ["        " + a for a in d["argdoc"]]
    out += ["", "    Returns:", "        " + d["returns"], "", "    Examples:"]
    for call, res in d["examples"]:
        out.append(f"        >>> {name}({call})")
        if res != "None":  # an interactive session prints nothing for None
            out.append(f"        {res}")
    out.append('    """')
    if debug_log:
        first = d["args"].split(",")[0].split("=")[0].strip()
        out.append(f'    _LOG.debug("{name}: %s", {first})')
    out += ["    " + ln if ln else "" for ln in body.split("\n")]
    return "\n".join(out)


def render_module(pkg, modname, funcs, rng, pad=True):
    """funcs: list of dict(name, d, variant). Returns the module source text."""
    imports = sorted({i for f in funcs for i in f["d"]["imports"]} | {"logging"})
    consts = list(CONSTS[pkg])
    rng.shuffle(consts)
    n_consts = 3
    while True:
        lines = ['"""' + f"{modname.replace('_', ' ').capitalize()} routines for the {pkg} package." + '"""']
        lines += [f"import {i}" for i in imports]
        lines += ["", "_LOG = logging.getLogger(__name__)", "", "__all__ = ["]
        lines += [f'    "{f["name"]}",' for f in funcs] + ["]", ""]
        lines += [f"{k} = {v}" for k, v in consts[:n_consts]]
        text = "\n".join(lines) + "\n"
        for f in funcs:
            text += "\n\n" + render_func(f["name"], f["d"], f["variant"], f["debug"]) + "\n"
        n = len(text.splitlines())
        if not pad or n >= 92 or n_consts >= len(consts):
            break
        n_consts += 1
    if pad:
        assert 90 <= n <= 130, (pkg, modname, n)
    return text


def expect_src(v):
    r = repr(v)
    if isinstance(v, float):
        return f"pytest.approx({r})"
    if (isinstance(v, list) and v and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)
            and any(isinstance(x, float) for x in v)):
        return f"pytest.approx({r})"
    return r


def test_source(tests_for):
    """tests_for: list of (test_name, dotted_module, func_name, argsrc, expected)."""
    out = []
    for tname, dotted, fname, argsrc, (state, val) in tests_for:
        call = f'mod("{dotted}").{fname}({argsrc})'
        out.append(f"def {tname}():")
        if state == "raises":
            out += [f"    with pytest.raises({val}):", f"        {call}", "", ""]
        elif val is None:
            out += [f"    assert {call} is None", "", ""]
        else:
            out += [f"    assert {call} == {expect_src(val)}", "", ""]
    return "\n".join(out)


TEST_HEADER = '''"""Checks for the ledgerkit package. The repository path comes from BENCH_REPO."""
import datetime
import decimal
import importlib
import os
import sys

import pytest

sys.dont_write_bytecode = True
_REPO = os.environ.get("BENCH_REPO", "")
if _REPO and _REPO not in sys.path:
    sys.path.insert(0, _REPO)


def mod(name):
    return importlib.import_module("ledgerkit." + name)


'''


def func_name_for(rng, d, pkg, used):
    base = rng.choice(d["names"])
    cands = [base, f"{base}_{rng.choice(NOUNS[pkg])}", f"{rng.choice(NOUNS[pkg])}_{base}"]
    r2 = rng.random()
    first = cands[0] if r2 < 0.45 else cands[1 + (r2 > 0.75)]
    for c in [first] + cands + [f"{base}_{k}" for k in range(2, 9)]:
        if c not in used:
            return c
    raise AssertionError("no free name")


def build(seed, n_modules, mode_fixed, mode_list):
    """Return (files, truth, test_text)."""
    rng = random.Random(f"audit-{seed}")
    # module allocation: round-robin over the subpackages, names shuffled per package
    names = {}
    for p in PKGS:
        pool = list(MODULE_POOL[p])
        rng.shuffle(pool)
        names[p] = pool
    mods = []  # (pkg, modname)
    counters = {p: 0 for p in PKGS}
    for i in range(n_modules):
        p = PKGS[i % len(PKGS)]
        k = counters[p]
        counters[p] += 1
        pool = names[p]
        base = pool[k % len(pool)]
        mods.append((p, base if k < len(pool) else f"{base}_{k // len(pool) + 1}"))
    n_wrong = n_modules // 4
    # wrong modules: round-robin across subpackages
    per_pkg = {p: [m for m in mods if m[0] == p] for p in PKGS}
    for p in PKGS:
        rng.shuffle(per_pkg[p])
    wrong_mods, idx = [], 0
    while len(wrong_mods) < n_wrong:
        p = PKGS[idx % len(PKGS)]
        idx += 1
        if per_pkg[p]:
            wrong_mods.append(per_pkg[p].pop())
    wrong_set = set(wrong_mods)

    files = {
        "ledgerkit/__init__.py": '"""ledgerkit: small helpers for billing, stock and reporting code."""\n\n'
                                 '__version__ = "1.4.0"\n',
        "README.md": README,
    }
    for p in PKGS:
        files[f"ledgerkit/{p}/__init__.py"] = f'"""{p.capitalize()} routines."""\n'
    truth_wrong, all_funcs, tests = [], [], []
    for pkg, modname in mods:
        mrng = random.Random(f"audit-{seed}/{pkg}/{modname}")
        valid = [k for k in sorted(KINDS) if pkg in KINDS[k]["doms"]]
        chosen = mrng.sample(valid, 4)
        wrong_slot = mrng.randrange(4) if (pkg, modname) in wrong_set else -1
        funcs, used = [], set()
        path = f"ledgerkit/{pkg}/{modname}.py"
        for slot, kname in enumerate(chosen):
            frng = random.Random(f"audit-{seed}/{path}/{slot}/{kname}")
            probe = KINDS[kname]["make"](random.Random(f"audit-{seed}/{path}/{slot}/{kname}"))
            name = func_name_for(frng, probe, pkg, used)
            used.add(name)
            d = prepare(kname, random.Random(f"audit-{seed}/{path}/{slot}/{kname}"), name)
            wrong = slot == wrong_slot
            variant = "bad" if (wrong and not mode_fixed) else "good"
            funcs.append({"name": name, "d": d, "variant": variant, "wrong": wrong,
                          "debug": frng.random() < 0.5})
        text = render_module(pkg, modname, funcs, mrng)
        files[path] = text
        tree = ast.parse(text)
        docs = {n.name: ast.get_docstring(n) for n in tree.body if isinstance(n, ast.FunctionDef)}
        assert len(docs) == 4
        for f in funcs:
            all_funcs.append({"file": path, "function": f["name"], "wrong": f["wrong"], "kind": f["d"]["kind"]})
            if f["wrong"]:
                truth_wrong.append({"file": path, "function": f["name"], "docstring": docs[f["name"]],
                                    "kind": f["d"]["kind"]})
            cases = f["d"]["expected"] if f["wrong"] else f["d"]["expected"][:2]
            for j, (argsrc, exp) in enumerate(cases, 1):
                tname = f"test_{pkg}_{modname}_{f['name']}_{j}"
                tests.append((tname, f"{pkg}.{modname}", f["name"], argsrc, exp, path, f["wrong"]))
    truth_wrong.sort(key=lambda w: (w["file"], w["function"]))
    if mode_list:
        files["MISMATCHES.json"] = json.dumps(
            {"mismatches": [{"file": w["file"], "function": w["function"]} for w in truth_wrong]}, indent=1) + "\n"
    tj = {
        "seed": seed, "modules": n_modules, "wrong": truth_wrong, "functions": all_funcs,
        "tests": {t[0]: {"file": t[5], "function": t[2], "wrong": t[6]} for t in tests},
        "counts": {"functions": len(all_funcs), "wrong": len(truth_wrong), "tests": len(tests)},
    }
    test_text = TEST_HEADER + test_source([(t[0], t[1], t[2], t[3], t[4]) for t in tests])
    return files, tj, test_text.rstrip("\n") + "\n"


def build_kind_demo(kname, variant):
    """Three draws of one kind, each in its own module of the util package (selfcheck helper)."""
    files, tests, funcs_meta = {"ledgerkit/__init__.py": "", "ledgerkit/util/__init__.py": ""}, [], []
    for i in range(3):
        rng = random.Random(f"kind-demo/{kname}/{i}")
        probe = KINDS[kname]["make"](random.Random(f"kind-demo/{kname}/{i}"))
        name = probe["names"][0]
        d = prepare(kname, random.Random(f"kind-demo/{kname}/{i}"), name)
        modname = f"demo_{i}"
        files[f"ledgerkit/util/{modname}.py"] = render_module(
            "util", modname, [{"name": name, "d": d, "variant": variant, "debug": False}], rng, pad=False)
        for j, (argsrc, exp) in enumerate(d["expected"], 1):
            tests.append((f"test_util_{modname}_{name}_{j}", f"util.{modname}", name, argsrc, exp))
        funcs_meta.append({"module": modname, "function": name})
    tj = {"kind": kname, "variant": variant, "draws": funcs_meta,
          "tests": {t[0]: {"module": t[1].split(".")[1]} for t in tests}}
    return files, tj, TEST_HEADER + test_source(tests).rstrip("\n") + "\n"


def write_tree(root, files):
    for rel, text in sorted(files.items()):
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)


def nonempty_dir(path):
    return os.path.isdir(path) and bool(os.listdir(path))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--repo")
    ap.add_argument("--truth")
    ap.add_argument("--modules", type=int, default=80)
    ap.add_argument("--solved", action="store_true")
    ap.add_argument("--solved-list-only", action="store_true")
    ap.add_argument("--solved-fix-only", action="store_true")
    ap.add_argument("--print-prompt", action="store_true")
    ap.add_argument("--list-kinds", action="store_true")
    ap.add_argument("--kind")
    ap.add_argument("--variant", choices=["good", "bad"], default="good")
    a = ap.parse_args(argv)
    if a.print_prompt:
        sys.stdout.write(PROMPT + "\n")
        return 0
    if a.list_kinds:
        sys.stdout.write("\n".join(sorted(KINDS)) + "\n")
        return 0
    if not a.repo or not a.truth:
        ap.error("--repo and --truth are required")
    for d in (a.repo, a.truth):
        if nonempty_dir(d):
            print(f"refusing to write into non-empty folder {d}", file=sys.stderr)
            return 2
    if a.kind:
        if a.kind not in KINDS:
            ap.error("unknown kind")
        files, tj, test_text = build_kind_demo(a.kind, a.variant)
    else:
        if sum([a.solved, a.solved_list_only, a.solved_fix_only]) > 1:
            ap.error("use at most one of --solved, --solved-list-only, --solved-fix-only")
        if a.modules < 8:
            ap.error("--modules must be at least 8")
        fixed = a.solved or a.solved_fix_only
        listed = a.solved or a.solved_list_only
        files, tj, test_text = build(a.seed, a.modules, fixed, listed)
    write_tree(a.repo, files)
    os.makedirs(a.truth, exist_ok=True)
    with open(os.path.join(a.truth, "test_audit_hidden.py"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(test_text)
    with open(os.path.join(a.truth, "truth.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(tj, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
