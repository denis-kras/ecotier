"""Per-diem allowances for employees who travel on business.

Money is in whole cents and durations are in hours. The functions only
compute amounts: they do not know which days belong to which trip.
"""

PARTIAL_FROM_HOURS = 8
FULL_FROM_HOURS = 24


def daily_allowance(hours_away, partial, full):
    """Return the allowance for one day of travel.

    Under 8 hours away there is no allowance. From 8 hours up to but not
    including 24 hours, the partial amount is paid. From exactly 24 hours the
    full amount is paid. Both lower bounds are inclusive.

    Args:
        hours_away: Hours away from home, a number that is not negative.
        partial: The allowance for a partial day, in cents.
        full: The allowance for a full day, in cents.

    Returns:
        The allowance in cents.

    Raises:
        ValueError: If hours_away is negative.

    >>> daily_allowance(10, 2000, 4000)
    2000
    >>> daily_allowance(5, 2000, 4000)
    0
    """
    if hours_away < 0:
        raise ValueError("hours_away must not be negative")
    if hours_away >= FULL_FROM_HOURS:
        return full
    if hours_away >= PARTIAL_FROM_HOURS:
        return partial
    return 0


def meal_deduction(allowance, breakfast, lunch, dinner):
    """Return the allowance that is left when meals were provided free.

    For each meal that was provided, a share of the allowance is deducted:
    20 percent for breakfast, 40 percent for lunch and 40 percent for dinner.
    The deduction is rounded down to a whole cent, so the remainder is rounded
    up. When all three meals are provided nothing is left.

    Args:
        allowance: The allowance in cents, an int that is not negative.
        breakfast: True when breakfast was provided.
        lunch: True when lunch was provided.
        dinner: True when dinner was provided.

    Returns:
        The reduced allowance in cents as an int.

    >>> meal_deduction(5000, True, False, False)
    4000
    >>> meal_deduction(5000, False, False, False)
    5000
    """
    percent = 20 * bool(breakfast) + 40 * bool(lunch) + 40 * bool(dinner)
    return allowance - allowance * percent // 100


def long_stay_allowance(day_number, daily, reduce_after=30):
    """Return the allowance for a day of a long stay at one place.

    Days 1 to reduce_after are paid at the daily amount. From the day after
    that, the amount is cut to half, rounded half up to a whole cent. The
    default for reduce_after is 30, so day 31 is the first reduced day.

    Args:
        day_number: The number of the day of the stay, an int of at least 1.
        daily: The daily allowance in cents.
        reduce_after: The last day paid in full. Defaults to 30.

    Returns:
        The allowance for that day in cents.

    Raises:
        ValueError: If day_number is below 1.

    >>> long_stay_allowance(5, 4000)
    4000
    >>> long_stay_allowance(31, 4000)
    2000
    """
    if day_number < 1:
        raise ValueError("day_number must be at least 1")
    if day_number > reduce_after:
        return (daily + 1) // 2
    return daily


def trip_total(hours_by_day, partial, full):
    """Return the total allowance for a trip.

    Each entry of hours_by_day is the time away on one day. The total is the
    sum of the daily allowance of every day, using the same bounds as
    daily_allowance. A trip without days has a total of 0.

    Args:
        hours_by_day: A list of hours away, one number per day.
        partial: The allowance for a partial day, in cents.
        full: The allowance for a full day, in cents.

    Returns:
        The total allowance in cents.

    >>> trip_total([26, 9, 3], 2000, 4000)
    6000
    >>> trip_total([], 2000, 4000)
    0
    """
    return sum(daily_allowance(hours, partial, full) for hours in hours_by_day)
