"""Energy conversions and household electricity arithmetic.

Energy values are floats, money is in whole cents. The functions keep no
tariff tables outside this file.
"""

_TIERS = ((100, 12), (300, 15))
_TOP_RATE = 22


def kcal_to_kj(kcal):
    """Convert food calories (kcal) to kilojoules.

    One kcal is 4.184 kJ. The result is rounded to 1 decimal with Python's
    round.

    Args:
        kcal: Energy in kilocalories, not negative.

    Returns:
        The energy in kJ as a float.

    Raises:
        ValueError: If kcal is negative.

    >>> kcal_to_kj(100)
    418.4
    >>> kcal_to_kj(0)
    0.0
    """
    if kcal < 0:
        raise ValueError("kcal must not be negative")
    return round(kcal * 4.184, 1)


def btu_to_kwh(btu):
    """Convert British thermal units to kilowatt hours.

    One BTU is 0.000293071 kWh. The result is rounded to 4 decimals with
    Python's round.

    Args:
        btu: Energy in BTU, not negative.

    Returns:
        The energy in kWh as a float.

    Raises:
        ValueError: If btu is negative.

    >>> btu_to_kwh(10000)
    2.9307
    >>> btu_to_kwh(0)
    0.0
    """
    if btu < 0:
        raise ValueError("btu must not be negative")
    return round(btu * 0.000293071, 4)


def appliance_kwh(watts, hours_per_day, days=1):
    """Return the energy an appliance uses over a number of days.

    The energy is watts times hours per day times days, divided by 1000, and
    rounded to 3 decimals with Python's round. Days default to 1.

    Args:
        watts: Power draw in watts, not negative.
        hours_per_day: Daily running time in hours, from 0 to 24.
        days: Number of days, an int that is not negative. Defaults to 1.

    Returns:
        The energy in kWh as a float.

    Raises:
        ValueError: If watts or days is negative, or hours_per_day is outside
            0 to 24.

    >>> appliance_kwh(1500, 2)
    3.0
    >>> appliance_kwh(60, 5, days=30)
    9.0
    """
    if watts < 0 or days < 0:
        raise ValueError("watts and days must not be negative")
    if not 0 <= hours_per_day <= 24:
        raise ValueError("hours_per_day must be from 0 to 24")
    return round(watts * hours_per_day * days / 1000, 3)


def tiered_bill_cents(kwh):
    """Price a month of electricity with three marginal tiers.

    The first 100 kWh cost 12 cents each, the kWh from 100 up to 300 cost 15
    cents each and every kWh above 300 costs 22 cents. Each rate applies only
    to the kWh inside its own band, not to the whole usage. The total is
    rounded half up to a whole cent.

    Args:
        kwh: Energy used in the month, not negative.

    Returns:
        The bill in cents as an int.

    Raises:
        ValueError: If kwh is negative.

    >>> tiered_bill_cents(50)
    600
    >>> tiered_bill_cents(100)
    1200
    """
    if kwh < 0:
        raise ValueError("kwh must not be negative")
    total = 0.0
    floor = 0
    for ceiling, rate in _TIERS:
        total += max(min(kwh, ceiling) - floor, 0) * rate
        floor = ceiling
    total += max(kwh - floor, 0) * _TOP_RATE
    return int(total + 0.5)
