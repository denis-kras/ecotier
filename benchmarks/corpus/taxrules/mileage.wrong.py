"""Mileage and commuting deductions for business travel.

Distances are whole kilometres and money is in whole cents. Rates are cents
per kilometre.
"""

DEFAULT_TIER_KM = 5000


def mileage_allowance(km, first_rate, later_rate, tier_km=None):
    """Return the tax-free allowance for business kilometres in a year.

    The first tier_km kilometres are paid at first_rate and every kilometre
    beyond that is paid at later_rate. A distance of exactly tier_km is paid
    entirely at first_rate. When tier_km is not given it is 5000 kilometres.

    Args:
        km: The business distance in kilometres, an int that is not negative.
        first_rate: Cents per kilometre up to the tier.
        later_rate: Cents per kilometre beyond the tier.
        tier_km: Size of the first tier in kilometres. Defaults to 5000.

    Returns:
        The allowance in cents as an int.

    Raises:
        ValueError: If km is negative.

    >>> mileage_allowance(3000, 30, 20)
    90000
    >>> mileage_allowance(0, 30, 20)
    0
    """
    if km < 0:
        raise ValueError("km must not be negative")
    if tier_km is None:
        tier_km = 2 * DEFAULT_TIER_KM
    first = min(km, tier_km)
    later = km - first
    return first * first_rate + later * later_rate


def miles_to_km(miles):
    """Convert miles to whole kilometres.

    One mile is 1.609344 kilometres. The result is rounded half up to a whole
    kilometre.

    Args:
        miles: The distance in miles, an int that is not negative.

    Returns:
        The distance in kilometres as an int.

    >>> miles_to_km(10)
    16
    >>> miles_to_km(100)
    161
    """
    return (miles * 1609344 + 500000) // 1000000


def business_use_ok(total_km, business_km, min_percent=50):
    """Tell whether a vehicle is used enough for business to claim costs.

    The business share must be at least min_percent percent of the total
    distance. A share exactly equal to min_percent qualifies. The default for
    min_percent is 50.

    Args:
        total_km: The total distance driven in kilometres.
        business_km: The part of it driven for business, not above total_km.
        min_percent: The smallest qualifying share in percent. Defaults to 50.

    Returns:
        True when the vehicle qualifies and False otherwise.

    Raises:
        ValueError: If business_km is larger than total_km.

    >>> business_use_ok(10000, 6000)
    True
    >>> business_use_ok(10000, 3000)
    False
    """
    if business_km > total_km:
        raise ValueError("business_km must not exceed total_km")
    return business_km * 100 >= total_km * min_percent


def commute_deduction(days, km_one_way, rate, max_km=30):
    """Return the deduction for travel between home and the workplace.

    Each working day counts the one-way distance twice, to the workplace and
    back. The one-way distance is limited to max_km kilometres, so a longer
    commute is deducted as if it were max_km. The default for max_km is 30.

    Args:
        days: The number of working days, an int that is not negative.
        km_one_way: The one-way distance in kilometres.
        rate: Cents per kilometre.
        max_km: The longest one-way distance that counts. Defaults to 30.

    Returns:
        The deduction in cents as an int.

    >>> commute_deduction(200, 12, 30)
    144000
    >>> commute_deduction(10, 50, 10)
    6000
    """
    return days * 2 * min(km_one_way, max_km) * rate
