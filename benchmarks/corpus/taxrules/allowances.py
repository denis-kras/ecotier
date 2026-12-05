"""Personal and family allowances that reduce taxable income.

All amounts are in whole cents. Percentages are whole numbers.
"""

DEFAULT_MAX_CHILDREN = 4


def personal_allowance(income, base, taper_start, taper_percent):
    """Return the personal allowance, reduced for high incomes.

    The allowance is the base amount while the income is at or below
    taper_start. Above it, the allowance is reduced by taper_percent percent
    of the part of the income over taper_start. The reduction is rounded down
    to a whole cent, and the allowance never falls below 0.

    Args:
        income: The income in cents, an int that is not negative.
        base: The full allowance in cents.
        taper_start: The income in cents above which the allowance shrinks.
        taper_percent: The reduction per cent of excess income, in percent.

    Returns:
        The allowance in cents as an int.

    >>> personal_allowance(5000000, 1250000, 10000000, 50)
    1250000
    >>> personal_allowance(11000000, 1250000, 10000000, 50)
    750000
    """
    if income <= taper_start:
        return base
    reduction = (income - taper_start) * taper_percent // 100
    return max(0, base - reduction)


def taxable_income(income, allowance):
    """Return the income that is left to tax after the allowance.

    This is the income minus the allowance. When the allowance is larger than
    the income, the result is 0 and never negative. An allowance of exactly the
    income also gives 0.

    Args:
        income: The income in cents, an int that is not negative.
        allowance: The total allowance in cents, an int that is not negative.

    Returns:
        The taxable income in cents as an int.

    Raises:
        ValueError: If income or allowance is negative.

    >>> taxable_income(3000000, 1200000)
    1800000
    >>> taxable_income(500000, 1200000)
    0
    """
    if income < 0 or allowance < 0:
        raise ValueError("income and allowance must not be negative")
    return max(0, income - allowance)


def child_allowance(children, per_child, max_children=None):
    """Return the allowance for the children of a taxpayer.

    Each child counts for per_child cents, but at most max_children children
    are counted. When max_children is not given, the limit is
    DEFAULT_MAX_CHILDREN, which is 4. Children above the limit add nothing.

    Args:
        children: The number of children, an int that is not negative.
        per_child: The allowance for one child, in cents.
        max_children: The most children that count, or None for the default.

    Returns:
        The total child allowance in cents.

    Raises:
        ValueError: If children is negative.

    >>> child_allowance(2, 100000)
    200000
    >>> child_allowance(0, 100000)
    0
    """
    if children < 0:
        raise ValueError("children must not be negative")
    if max_children is None:
        max_children = DEFAULT_MAX_CHILDREN
    return per_child * min(children, max_children)


def age_supplement(age, supplement, from_age=65):
    """Return the extra allowance for older taxpayers.

    The supplement is granted from the birthday on which the taxpayer reaches
    from_age, so a taxpayer whose age is exactly from_age receives it. A
    younger taxpayer receives 0. The default for from_age is 65.

    Args:
        age: The age in whole years, an int that is not negative.
        supplement: The supplement in cents.
        from_age: The first age that qualifies. Defaults to 65.

    Returns:
        The supplement in cents, or 0.

    >>> age_supplement(70, 80000)
    80000
    >>> age_supplement(40, 80000)
    0
    """
    if age >= from_age:
        return supplement
    return 0
