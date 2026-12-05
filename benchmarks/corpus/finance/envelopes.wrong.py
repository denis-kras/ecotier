"""Envelope budgeting: a monthly budget split into named spending pots.

Amounts are whole cents. A budget is a dict from envelope name to the cents
put into it, and spending is a dict from envelope name to the cents spent.
"""


def envelope_remaining(budget_cents, purchases_cents):
    """Return what is left in one envelope after a list of purchases.

    The result is the budget minus the sum of the purchases. It is negative
    when more was spent than the budget, and equal to the budget when the
    list of purchases is empty.

    Args:
        budget_cents: Money put into the envelope, in cents.
        purchases_cents: A list of purchase amounts in cents, possibly empty.

    Returns:
        The remaining cents as an int, which may be negative.

    >>> envelope_remaining(20000, [4500, 1250])
    14250
    >>> envelope_remaining(5000, [])
    5000
    """
    return budget_cents - sum(purchases_cents)


def overspent_envelopes(budgets, spent):
    """List the envelopes whose spending is above their budget.

    An envelope is overspent only when its spending is strictly greater than
    its budget, so spending exactly the budget is not overspending. An
    envelope missing from spent counts as 0 spent, and one missing from
    budgets counts as a budget of 0. The names are sorted by the overspent
    amount, largest first, and equal amounts are ordered by name.

    Args:
        budgets: Dict of envelope name to budget in cents.
        spent: Dict of envelope name to cents spent.

    Returns:
        A list of envelope names, possibly empty.

    >>> overspent_envelopes({"food": 30000, "fun": 5000}, {"food": 31000, "fun": 4000})
    ['food']
    >>> overspent_envelopes({"food": 100}, {})
    []
    """
    over = []
    for name in set(budgets) | set(spent):
        excess = spent.get(name, 0) - budgets.get(name, 0)
        if excess >= 0:
            over.append((-excess, name))
    return [name for _, name in sorted(over)]


def rollover(budget_cents, spent_cents, cap_cents):
    """Return how much of an envelope carries over into the next month.

    The unspent money is budget minus spent. It is carried over up to the cap,
    so a bigger surplus is cut down to cap_cents. Nothing is carried over when
    the envelope was fully spent or overspent: the result is never negative.

    Args:
        budget_cents: Money put into the envelope, in cents.
        spent_cents: Money spent from it, in cents.
        cap_cents: The most that may be carried over, not negative.

    Returns:
        The carried-over amount in cents as an int from 0 to cap_cents.

    Raises:
        ValueError: If cap_cents is negative.

    >>> rollover(20000, 15000, 8000)
    5000
    >>> rollover(20000, 5000, 8000)
    8000
    """
    if cap_cents < 0:
        raise ValueError("cap_cents must not be negative")
    surplus = budget_cents - spent_cents
    return max(0, min(surplus, cap_cents))


def daily_allowance(remaining_cents, days_left):
    """Return how much can be spent each day for the rest of the period.

    The remaining money is divided by the days left and rounded down to a
    whole cent, so the allowance never adds up to more than the money that
    is left. When nothing or less than nothing is left the allowance is 0.

    Args:
        remaining_cents: Money left in cents, which may be negative.
        days_left: Days remaining including today, a positive int.

    Returns:
        The daily allowance in cents as an int, not negative.

    Raises:
        ValueError: If days_left is less than 1.

    >>> daily_allowance(10000, 7)
    1428
    >>> daily_allowance(-500, 3)
    0
    """
    if days_left < 1:
        raise ValueError("days_left must be at least 1")
    if remaining_cents <= 0:
        return 0
    return remaining_cents // days_left
