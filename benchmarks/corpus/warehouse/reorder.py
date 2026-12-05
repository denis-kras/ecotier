"""Reorder planning for one stock item: when to reorder and how much to order.

Quantities are whole units of stock and demand is expressed per day. Nothing
here reads a calendar or keeps state between calls.
"""

import math


def reorder_point(daily_demand, lead_days, safety_stock=0):
    """Return the stock level at which a replenishment order is triggered.

    The point is the demand expected during the lead time, rounded up to a
    whole unit, plus the safety stock. The safety stock is added as given and
    is not rounded.

    Args:
        daily_demand: Average units sold per day, a number that is not
            negative.
        lead_days: Supplier lead time in days, a number that is not negative.
        safety_stock: Extra units held as a buffer. Defaults to 0.

    Returns:
        The reorder point in units.

    Raises:
        ValueError: If daily_demand or lead_days is negative.

    >>> reorder_point(12, 5, 20)
    80
    >>> reorder_point(2.5, 3)
    8
    """
    if daily_demand < 0 or lead_days < 0:
        raise ValueError("demand and lead time must not be negative")
    return math.ceil(daily_demand * lead_days) + safety_stock


def needs_reorder(on_hand, on_order, point):
    """Tell whether an order should be placed now.

    The stock position is the units on hand plus the units already on order.
    An order is needed when the position is at or below the reorder point, so
    a position exactly equal to the point does need an order.

    Args:
        on_hand: Units physically in stock, an int that is not negative.
        on_order: Units ordered but not yet received, an int that is not
            negative.
        point: The reorder point in units.

    Returns:
        True when an order is needed and False otherwise.

    >>> needs_reorder(30, 10, 50)
    True
    >>> needs_reorder(60, 20, 50)
    False
    """
    return on_hand + on_order <= point


def order_quantity(position, target_level, case_size=1):
    """Return how many units to order to refill the stock position.

    The shortfall is the target level minus the position. It is rounded up to
    a whole number of cases, so the result is always a multiple of case_size.
    When the position is already at or above the target the result is 0.

    Args:
        position: Units on hand plus units on order.
        target_level: The level to refill to, in units.
        case_size: Units in one supplier case, an int of at least 1. Defaults
            to 1.

    Returns:
        The units to order, an int that is a multiple of case_size.

    Raises:
        ValueError: If case_size is less than 1.

    >>> order_quantity(35, 100, 12)
    72
    >>> order_quantity(120, 100)
    0
    """
    if case_size < 1:
        raise ValueError("case_size must be at least 1")
    shortfall = target_level - position
    if shortfall <= 0:
        return 0
    return -(-shortfall // case_size) * case_size


def days_of_cover(on_hand, daily_demand):
    """Return how many whole days the current stock will last.

    The result is on_hand divided by daily_demand, rounded down to a whole
    day. When daily_demand is 0 the stock never runs out and the result is
    None.

    Args:
        on_hand: Units in stock, a number that is not negative.
        daily_demand: Average units sold per day, a number that is not
            negative.

    Returns:
        The number of full days as an int, or None when daily_demand is 0.

    >>> days_of_cover(50, 12)
    4
    >>> days_of_cover(10, 0) is None
    True
    """
    if daily_demand == 0:
        return None
    return int(on_hand // daily_demand)
