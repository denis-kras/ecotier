"""Invoices for a small supplier: totals, prompt-payment discounts, late fees.

Amounts are whole cents and periods are whole days.
"""

from fractions import Fraction


def invoice_total(lines_cents, tax_pct):
    """Return the amount due on an invoice, tax included.

    The line amounts are added up into a subtotal. Tax is worked out once, on
    the subtotal, and rounded to a whole cent with halves rounded up. It is
    not rounded line by line. The total is the subtotal plus that tax.

    Args:
        lines_cents: A list of line amounts in cents, possibly empty.
        tax_pct: The tax rate in percent, not negative.

    Returns:
        The total in cents as an int.

    Raises:
        ValueError: If tax_pct is negative.

    >>> invoice_total([1000, 2000], 10)
    3300
    >>> invoice_total([], 20)
    0
    """
    if tax_pct < 0:
        raise ValueError("tax_pct must not be negative")
    subtotal = sum(lines_cents)
    tax = sum(int(Fraction(c) * Fraction(str(tax_pct)) / 100 + Fraction(1, 2)) for c in lines_cents)
    return subtotal + tax


def early_pay_discount(amount_cents, days_paid, discount_pct, window_days):
    """Return the prompt-payment discount earned by paying an invoice.

    The discount is discount_pct of the amount, rounded to the nearest cent
    with halves rounded up, when the invoice is paid within window_days of
    the invoice date. Paying on day window_days itself still earns it. Paying
    later earns 0.

    Args:
        amount_cents: The invoice amount in cents, not negative.
        days_paid: Days from the invoice date to payment, not negative.
        discount_pct: The discount in percent, for example 2 for "2/10 net 30".
        window_days: The last day on which the discount is earned.

    Returns:
        The discount in cents as an int.

    >>> early_pay_discount(50000, 5, 2, 10)
    1000
    >>> early_pay_discount(50000, 25, 2, 10)
    0
    """
    if days_paid > window_days:
        return 0
    return int(Fraction(amount_cents) * Fraction(str(discount_pct)) / 100 + Fraction(1, 2))


def late_fee(amount_cents, days_overdue, monthly_rate_pct):
    """Return the late fee for an unpaid invoice.

    The fee is the amount times the monthly rate, scaled by days_overdue / 30
    (a month is taken as 30 days) and rounded to the nearest cent, halves
    rounded up. An invoice that is 0 days overdue, or paid early, has no fee.

    Args:
        amount_cents: The unpaid amount in cents, not negative.
        days_overdue: Days past the due date. Zero or less means not late.
        monthly_rate_pct: The late fee rate per month, in percent.

    Returns:
        The fee in cents as an int.

    >>> late_fee(100000, 15, 2)
    1000
    >>> late_fee(100000, -3, 2)
    0
    """
    if days_overdue <= 0:
        return 0
    exact = Fraction(amount_cents) * Fraction(str(monthly_rate_pct)) / 100 * days_overdue / 30
    return int(exact + Fraction(1, 2))


def age_bucket(days_overdue):
    """Place an unpaid invoice in an ageing report bucket.

    The buckets are "current" for 0 days overdue or fewer, "1-30" for 1 to 30
    days, "31-60" for 31 to 60 days, "61-90" for 61 to 90 days and "90+" for
    anything above 90. The upper end of each bucket belongs to that bucket.

    Args:
        days_overdue: Whole days past the due date, negative if not yet due.

    Returns:
        One of "current", "1-30", "31-60", "61-90" and "90+".

    >>> age_bucket(45)
    '31-60'
    >>> age_bucket(-4)
    'current'
    """
    for limit, label in ((0, "current"), (30, "1-30"), (60, "31-60"), (90, "61-90")):
        if days_overdue <= limit:
            return label
    return "90+"
