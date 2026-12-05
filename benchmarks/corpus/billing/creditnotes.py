"""Credit notes: how much may be credited, who it is applied to, and status.

Money is an int number of cents. Nothing here keeps state.
"""


def credit_note_amount(invoice_cents, credited_cents, requested_cents):
    """Return the amount a new credit note may be issued for.

    The credit is the requested amount, but never more than what can still
    be credited, which is the invoice amount minus what has already been
    credited. When nothing can be credited any more the result is 0.

    Args:
        invoice_cents: Invoice amount in cents, an int, not negative.
        credited_cents: Total already credited, an int, not negative.
        requested_cents: Credit that was asked for, an int, not negative.

    Returns:
        The credit to issue in cents as an int.

    Raises:
        ValueError: If requested_cents is negative.

    >>> credit_note_amount(10000, 2000, 3000)
    3000
    >>> credit_note_amount(10000, 0, 10000)
    10000
    """
    if requested_cents < 0:
        raise ValueError("requested_cents must not be negative")
    available = max(0, invoice_cents - credited_cents)
    return min(requested_cents, available)


def remaining_balance(invoice_cents, paid_cents, credited_cents=0):
    """Return what a customer still owes on an invoice.

    The balance is the invoice amount minus the payments minus the credits.
    An invoice that is overpaid or over-credited owes 0, never a negative
    number. Credits default to 0.

    Args:
        invoice_cents: Invoice amount in cents, an int, not negative.
        paid_cents: Total payments received in cents, not negative.
        credited_cents: Total credit notes in cents. Defaults to 0.

    Returns:
        The amount owed in cents as an int.

    >>> remaining_balance(10000, 4000, 1000)
    5000
    >>> remaining_balance(1000, 1500)
    0
    """
    return max(0, invoice_cents - paid_cents - credited_cents)


def apply_credit_to_invoices(credit_cents, balances):
    """Spread one credit over open invoices, in the order they are listed.

    Each invoice receives the smaller of its own balance and the credit that
    is still left, so earlier invoices are cleared first. Credit that is left
    after every invoice is covered is not allocated to anything.

    Args:
        credit_cents: Credit available in cents, an int, not negative.
        balances: A list of open balances in cents, each not negative.

    Returns:
        A list of allocations in cents, one per balance, in the same order.

    >>> apply_credit_to_invoices(500, [300, 400])
    [300, 200]
    >>> apply_credit_to_invoices(100, [])
    []
    """
    left = credit_cents
    allocations = []
    for balance in balances:
        share = min(balance, left)
        allocations.append(share)
        left -= share
    return allocations


def credit_status(invoice_cents, credited_cents):
    """Classify how much of an invoice has been credited.

    The result is "none" when nothing is credited, "partial" when the credit
    is above 0 but below the invoice amount, "full" when the credit equals
    the invoice amount exactly, and "over" when it is more than the invoice.

    Args:
        invoice_cents: Invoice amount in cents, an int, not negative.
        credited_cents: Total credited in cents, an int, not negative.

    Returns:
        One of "none", "partial", "full" and "over".

    >>> credit_status(5000, 1000)
    'partial'
    >>> credit_status(5000, 0)
    'none'
    """
    if credited_cents == 0:
        return "none"
    if credited_cents < invoice_cents:
        return "partial"
    if credited_cents == invoice_cents:
        return "full"
    return "over"
