"""Payment terms: due dates, term strings, early-payment discounts, lateness.

Dates are datetime.date values and money is an int number of cents.
"""
from datetime import date, timedelta


def due_date(invoice_date, net_days=None):
    """Return the date on which an invoice falls due.

    The due date is the invoice date plus net_days calendar days. A net_days
    of 0 makes the invoice due on its own date. When net_days is not given,
    or is None, it is 30.

    Args:
        invoice_date: A datetime.date, the date on the invoice.
        net_days: Days allowed for payment, an int that is not negative, or
            None for the default of 30.

    Returns:
        The due date as a datetime.date.

    Raises:
        ValueError: If net_days is negative.

    >>> due_date(date(2026, 1, 20), 15)
    datetime.date(2026, 2, 4)
    >>> due_date(date(2026, 3, 1), 0)
    datetime.date(2026, 3, 1)
    """
    if net_days is None:
        net_days = 30
    if net_days < 0:
        raise ValueError("net_days must not be negative")
    return invoice_date + timedelta(days=net_days)


def parse_terms(text):
    """Read a payment terms string such as "2/10 net 30" or "net 45".

    The form "P/D net N" means P percent discount if paid within D days and
    N days in all. The form "net N" has no discount, so P and D are 0. Case
    and surrounding spaces are ignored.

    Args:
        text: The terms string.

    Returns:
        A tuple (discount_percent, discount_days, net_days) of ints.

    Raises:
        ValueError: If the text is in neither form.

    >>> parse_terms("2/10 net 30")
    (2, 10, 30)
    >>> parse_terms(" NET 45 ")
    (0, 0, 45)
    """
    words = text.strip().lower().split()
    try:
        if len(words) == 2 and words[0] == "net":
            return 0, 0, int(words[1])
        if len(words) == 3 and words[1] == "net":
            percent, days = words[0].split("/")
            return int(percent), int(days), int(words[2])
    except ValueError:
        pass
    raise ValueError("unrecognised terms: " + text)


def early_payment_discount(amount_cents, days_taken, terms):
    """Return the discount earned by paying early under the given terms.

    The terms string is read as in parse_terms. The discount applies when
    days_taken is no more than the discount days, so paying on the last
    discount day still earns it. It is the percent of the amount, rounded
    down to a whole cent. Paying later, or terms without a discount, gives 0.

    Args:
        amount_cents: Invoice amount in cents, an int, not negative.
        days_taken: Days from the invoice date to payment, an int, not
            negative.
        terms: A terms string such as "2/10 net 30".

    Returns:
        The discount in cents as an int.

    >>> early_payment_discount(10000, 8, "2/10 net 30")
    200
    >>> early_payment_discount(10000, 11, "2/10 net 30")
    0
    """
    percent, discount_days, _ = parse_terms(terms)
    if days_taken > discount_days:
        return 0
    return amount_cents * percent // 100


def days_overdue(due, as_of):
    """Return how many whole days an invoice is past its due date.

    The count is the number of days from the due date to the as_of date. On
    the due date itself, and before it, the invoice is not overdue and the
    result is 0.

    Args:
        due: The due date, a datetime.date.
        as_of: The date to measure on, a datetime.date.

    Returns:
        The days overdue as an int that is not negative.

    >>> days_overdue(date(2026, 2, 1), date(2026, 2, 11))
    10
    >>> days_overdue(date(2026, 2, 1), date(2026, 2, 1))
    0
    """
    return max(0, (as_of - due).days)
