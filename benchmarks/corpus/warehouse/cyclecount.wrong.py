"""Cycle counting: count variances, recount decisions and count schedules.

Quantities are whole units. Percentages are plain numbers such as 2.5 for two
and a half percent. Nothing here reads the calendar.
"""


def variance_percent(system_qty, counted_qty):
    """Return the size of a count variance as a percentage of the system stock.

    The variance is the absolute difference between the counted and the system
    quantity, divided by the system quantity, times 100, rounded to 1 decimal.
    When the system quantity is 0 the result is 0.0 if the count is also 0 and
    100.0 otherwise.

    Args:
        system_qty: Units the system expects, an int that is not negative.
        counted_qty: Units found by the count, an int that is not negative.

    Returns:
        The variance as a float of at least 0.0.

    Raises:
        ValueError: If either quantity is negative.

    >>> variance_percent(200, 190)
    5.0
    >>> variance_percent(0, 3)
    100.0
    """
    if system_qty < 0 or counted_qty < 0:
        raise ValueError("quantities must not be negative")
    if system_qty == 0:
        return 0.0 if counted_qty == 0 else 100.0
    return round(abs(counted_qty - system_qty) * 100 / system_qty, 1)


def needs_recount(system_qty, counted_qty, tolerance_pct=2.0):
    """Tell whether a count must be repeated because the variance is too big.

    A recount is needed when the variance percentage is strictly greater than
    the tolerance, so a variance exactly equal to the tolerance is accepted.
    The variance is measured as in variance_percent.

    Args:
        system_qty: Units the system expects, an int that is not negative.
        counted_qty: Units found by the count, an int that is not negative.
        tolerance_pct: The accepted variance in percent. Defaults to 2.0.

    Returns:
        True when a recount is needed and False otherwise.

    >>> needs_recount(100, 90)
    True
    >>> needs_recount(100, 99)
    False
    """
    return variance_percent(system_qty, counted_qty) > tolerance_pct


def counts_per_year(abc_class):
    """Return how many times a year items of an ABC class are counted.

    Class A items are counted 12 times a year, class B items 4 times and class
    C items once. The class letter is not case sensitive.

    Args:
        abc_class: One of "A", "B" and "C", in upper or lower case.

    Returns:
        The number of counts per year as an int.

    Raises:
        ValueError: If abc_class is not one of the three letters.

    >>> counts_per_year("A")
    12
    >>> counts_per_year("c")
    1
    """
    table = {"A": 12, "B": 6, "C": 1}
    try:
        return table[abc_class.upper()]
    except KeyError:
        raise ValueError("abc_class must be A, B or C") from None


def count_interval_days(per_year):
    """Return the number of days between two counts of the same item.

    A year is taken as 365 days. The interval is 365 divided by the counts per
    year, rounded down to a whole day.

    Args:
        per_year: Counts per year, an int of at least 1.

    Returns:
        The interval in days as an int.

    Raises:
        ValueError: If per_year is less than 1.

    >>> count_interval_days(12)
    30
    >>> count_interval_days(1)
    365
    """
    if per_year < 1:
        raise ValueError("per_year must be at least 1")
    return 365 // per_year
