"""ABC analysis of stock: usage value, classes, turnover and slow movers.

Money values are integers in cents. Items are identified by sku strings. The
functions are pure and never modify their arguments.
"""


def usage_value(annual_units, unit_cost_cents):
    """Return the yearly consumption value of an item in cents.

    The value is the units used in a year times the cost of one unit. An item
    that is not used at all has a value of 0.

    Args:
        annual_units: Units used per year, an int that is not negative.
        unit_cost_cents: Cost of one unit in cents, an int that is not
            negative.

    Returns:
        The usage value in cents as an int.

    Raises:
        ValueError: If either argument is negative.

    >>> usage_value(1200, 350)
    420000
    >>> usage_value(0, 999)
    0
    """
    if annual_units < 0 or unit_cost_cents < 0:
        raise ValueError("arguments must not be negative")
    return annual_units * unit_cost_cents


def classify_by_share(values):
    """Assign an ABC class to every item from its share of the total value.

    Items are walked from the highest value to the lowest, with equal values
    ordered by sku. The first item is always class A. Any other item is A while
    the running total including it is at most 80 percent of the grand total,
    otherwise B while it is at most 95 percent, otherwise C. When the grand
    total is 0 every item is class C.

    Args:
        values: A dict from sku to usage value, with values not negative.

    Returns:
        A dict from sku to "A", "B" or "C".

    >>> classify_by_share({"x": 50, "y": 35, "z": 15})
    {'x': 'A', 'y': 'B', 'z': 'C'}
    >>> classify_by_share({})
    {}
    """
    total = sum(values.values())
    order = sorted(values, key=lambda sku: (-values[sku], sku))
    classes = {}
    running = 0
    for rank, sku in enumerate(order):
        running += values[sku]
        if total == 0:
            classes[sku] = "C"
        elif rank == 0 or running * 100 <= 80 * total:
            classes[sku] = "A"
        elif running * 100 <= 95 * total:
            classes[sku] = "B"
        else:
            classes[sku] = "C"
    return classes


def turnover_ratio(cogs_cents, avg_inventory_cents):
    """Return how many times the average stock was sold in the period.

    The ratio is the cost of goods sold divided by the average inventory
    value, rounded to 2 decimals.

    Args:
        cogs_cents: Cost of goods sold in cents, not negative.
        avg_inventory_cents: Average inventory value in cents, positive.

    Returns:
        The turnover ratio as a float.

    Raises:
        ValueError: If avg_inventory_cents is not positive or cogs_cents is
            negative.

    >>> turnover_ratio(900000, 300000)
    3.0
    >>> turnover_ratio(100000, 300000)
    0.33
    """
    if avg_inventory_cents <= 0 or cogs_cents < 0:
        raise ValueError("inventory must be positive and cogs not negative")
    return round(cogs_cents / avg_inventory_cents, 2)


def slow_movers(days_since_sale, limit_days=90):
    """List the items that have not sold for a long time.

    An item is a slow mover when the days since its last sale are at least
    limit_days, so an item that last sold exactly limit_days ago is included.

    Args:
        days_since_sale: A dict from sku to whole days since the last sale.
        limit_days: The number of idle days that makes an item slow. Defaults
            to 90.

    Returns:
        A list of the slow skus in alphabetical order.

    >>> slow_movers({"b": 120, "a": 95, "c": 10})
    ['a', 'b']
    >>> slow_movers({"a": 30}, 30)
    ['a']
    """
    return sorted(sku for sku, days in days_since_sale.items() if days >= limit_days)
