"""Replenishment sizing: economic order quantity, min/max orders and cycles.

Money is in cents and demand is in units per year. A year is 365 days. The
functions are pure and need nothing beyond the standard library.
"""

import math


def economic_order_qty(annual_demand, order_cost_cents, holding_cost_cents):
    """Return the economic order quantity in whole units.

    The quantity is the square root of two times the annual demand times the
    cost of placing one order, divided by the yearly holding cost of one unit.
    It is rounded to the nearest whole unit, and a value exactly halfway
    between two integers is rounded up.

    Args:
        annual_demand: Units used per year, a positive number.
        order_cost_cents: Cost of placing one order in cents, positive.
        holding_cost_cents: Cost of holding one unit for a year in cents,
            positive.

    Returns:
        The order quantity as an int.

    Raises:
        ValueError: If any argument is not positive.

    >>> economic_order_qty(1000, 8, 10)
    40
    >>> economic_order_qty(800, 100, 5)
    179
    """
    if annual_demand <= 0 or order_cost_cents <= 0 or holding_cost_cents <= 0:
        raise ValueError("all arguments must be positive")
    exact = math.sqrt(2 * annual_demand * order_cost_cents / holding_cost_cents)
    return math.floor(exact + 0.5)


def min_max_order(on_hand, min_level, max_level):
    """Return the units to order under a min/max replenishment rule.

    When the stock on hand is strictly below min_level, the order brings the
    stock up to max_level. When the stock is at or above min_level nothing is
    ordered.

    Args:
        on_hand: Units in stock including open orders, a number.
        min_level: The trigger level in units.
        max_level: The refill level in units, not below min_level.

    Returns:
        The units to order as a number that is not negative.

    Raises:
        ValueError: If max_level is below min_level.

    >>> min_max_order(8, 10, 40)
    32
    >>> min_max_order(10, 10, 40)
    0
    """
    if max_level < min_level:
        raise ValueError("max_level must not be below min_level")
    if on_hand < min_level:
        return max_level - on_hand
    return 0


def order_interval_days(annual_demand, order_qty):
    """Return the days that one order of the given size lasts.

    A year is taken as 365 days. The interval is 365 times the order quantity
    divided by the annual demand, rounded to the nearest whole day.

    Args:
        annual_demand: Units used per year, a positive number.
        order_qty: Units in one order, a positive number.

    Returns:
        The interval in days as an int.

    Raises:
        ValueError: If annual_demand or order_qty is not positive.

    >>> order_interval_days(36500, 1000)
    10
    >>> order_interval_days(36500, 2000)
    20
    """
    if annual_demand <= 0 or order_qty <= 0:
        raise ValueError("annual_demand and order_qty must be positive")
    return round(365 * order_qty / annual_demand)


def yearly_order_cost(annual_demand, order_qty, order_cost_cents):
    """Return the cost of placing all orders in a year.

    The number of orders is the annual demand divided by the order quantity,
    rounded up because a part order is still an order. Each order costs
    order_cost_cents.

    Args:
        annual_demand: Units used per year, a number that is not negative.
        order_qty: Units in one order, a positive number.
        order_cost_cents: Cost of placing one order in cents.

    Returns:
        The yearly ordering cost in cents.

    Raises:
        ValueError: If order_qty is not positive.

    >>> yearly_order_cost(1000, 400, 500)
    1500
    >>> yearly_order_cost(800, 400, 500)
    1000
    """
    if order_qty <= 0:
        raise ValueError("order_qty must be positive")
    return math.ceil(annual_demand / order_qty) * order_cost_cents
