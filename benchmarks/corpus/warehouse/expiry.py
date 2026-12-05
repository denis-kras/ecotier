"""Batch and expiry rules for perishable stock.

Dates are datetime.date values and shelf lives are whole days. A batch is
described by a tuple (batch_id, expiry_date) where batch_id is a string.
"""

from datetime import date, timedelta


def expiry_date(made_on, shelf_life_days):
    """Return the last day on which a batch may be sold.

    The expiry date is the production date plus the shelf life in days, so a
    batch made on 1 June with a shelf life of 10 days expires on 11 June. A
    shelf life of 0 expires on the production date itself.

    Args:
        made_on: The production date, a datetime.date.
        shelf_life_days: The shelf life in days, an int that is not negative.

    Returns:
        The expiry date as a datetime.date.

    Raises:
        ValueError: If shelf_life_days is negative.

    >>> expiry_date(date(2026, 6, 1), 10)
    datetime.date(2026, 6, 11)
    >>> expiry_date(date(2026, 12, 25), 7)
    datetime.date(2027, 1, 1)
    """
    if shelf_life_days < 0:
        raise ValueError("shelf_life_days must not be negative")
    return made_on + timedelta(days=shelf_life_days)


def is_sellable(expiry, today, min_days_left):
    """Tell whether a batch still has enough shelf life to be sold.

    The days left are the expiry date minus today. A batch is sellable when it
    has at least min_days_left days left, so a batch with exactly that many
    days left is sellable. A batch that has already expired is never sellable,
    even when min_days_left is 0 or negative.

    Args:
        expiry: The expiry date, a datetime.date.
        today: The date of the check, a datetime.date.
        min_days_left: The required days of remaining shelf life, an int.

    Returns:
        True when the batch may be sold and False otherwise.

    >>> is_sellable(date(2026, 6, 20), date(2026, 6, 10), 10)
    True
    >>> is_sellable(date(2026, 6, 20), date(2026, 6, 15), 10)
    False
    """
    days_left = (expiry - today).days
    return days_left >= 0 and days_left >= min_days_left


def fefo_order(batches):
    """Order batches first expired, first out.

    The batch with the earliest expiry date comes first. Batches that expire
    on the same date are ordered by batch id, in ascending string order.

    Args:
        batches: A list of (batch_id, expiry_date) tuples, possibly empty.

    Returns:
        A new list of the same tuples in picking order.

    >>> fefo_order([("B", date(2026, 7, 2)), ("A", date(2026, 7, 1))])
    [('A', datetime.date(2026, 7, 1)), ('B', datetime.date(2026, 7, 2))]
    >>> fefo_order([])
    []
    """
    return sorted(batches, key=lambda b: (b[1], b[0]))


def expired_batches(batches, today):
    """Return the ids of the batches that have expired.

    A batch has expired when its expiry date is before today. A batch whose
    expiry date is today has not expired yet. The ids are sorted in ascending
    string order.

    Args:
        batches: A list of (batch_id, expiry_date) tuples, possibly empty.
        today: The date of the check, a datetime.date.

    Returns:
        A sorted list of batch ids.

    >>> expired_batches([("A", date(2026, 6, 1)), ("B", date(2026, 6, 2))], date(2026, 6, 2))
    ['A']
    >>> expired_batches([], date(2026, 6, 2))
    []
    """
    return sorted(batch_id for batch_id, expiry in batches if expiry < today)
