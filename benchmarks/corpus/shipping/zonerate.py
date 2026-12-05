"""Zone based parcel rates in cents, with distances in km and weights in kg."""

import math

_BASE = {1: 500, 2: 700, 3: 950, 4: 1300, 5: 1800}
_PER_KG = {1: 50, 2: 80, 3: 120, 4: 180, 5: 260}


def zone_for_distance(distance_km):
    """Return the rate zone for a delivery distance.

    Zone 1 is up to and including 50 km, zone 2 is up to and including 150 km,
    zone 3 is up to and including 400 km and zone 4 is up to and including
    900 km. Anything further is zone 5. A distance of 0 is zone 1.

    Args:
        distance_km: The distance in km, a number that is not negative.

    Returns:
        The zone as an int from 1 to 5.

    Raises:
        ValueError: If distance_km is negative.

    >>> zone_for_distance(30)
    1
    >>> zone_for_distance(1000)
    5
    """
    if distance_km < 0:
        raise ValueError("distance_km must not be negative")
    for zone, limit in ((1, 50), (2, 150), (3, 400), (4, 900)):
        if distance_km <= limit:
            return zone
    return 5


def zone_rate_cents(zone, weight_kg):
    """Return the price in cents for one parcel in a zone.

    The first kilogram (and any weight below it) costs the base rate of the
    zone. Every further started kilogram adds the per-kg rate of the zone, so
    2.1 kg counts as 3 kg and costs two per-kg amounts on top of the base.
    Base rates are 500, 700, 950, 1300 and 1800 cents for zones 1 to 5; the
    per-kg rates are 50, 80, 120, 180 and 260 cents.

    Args:
        zone: The zone, an int from 1 to 5.
        weight_kg: The charge weight in kg, a number above 0.

    Returns:
        The price in cents as an int.

    Raises:
        ValueError: If the zone is not 1 to 5 or the weight is not positive.

    >>> zone_rate_cents(2, 1)
    700
    >>> zone_rate_cents(3, 3.0)
    1190
    """
    if zone not in _BASE:
        raise ValueError("zone must be 1 to 5")
    if weight_kg <= 0:
        raise ValueError("weight_kg must be positive")
    extra_kg = max(0, math.ceil(weight_kg) - 1)
    return _BASE[zone] + extra_kg * _PER_KG[zone]


def apply_volume_discount(total_cents, monthly_parcels):
    """Return a monthly total after the volume discount.

    The discount depends on the parcels shipped in the month: none below 100
    parcels, 5 percent from 100 to 499, 10 percent from 500 to 1999 and 15
    percent from 2000 upwards. The discount amount is rounded down to a whole
    cent, so the customer never gets more than the stated percentage.

    Args:
        total_cents: The undiscounted total in cents, not negative.
        monthly_parcels: Parcels shipped in the month, an int not negative.

    Returns:
        The amount to pay in cents.

    Raises:
        ValueError: If total_cents or monthly_parcels is negative.

    >>> apply_volume_discount(10000, 100)
    9500
    >>> apply_volume_discount(10000, 99)
    10000
    """
    if total_cents < 0 or monthly_parcels < 0:
        raise ValueError("arguments must not be negative")
    percent = 0
    for minimum, tier in ((100, 5), (500, 10), (2000, 15)):
        if monthly_parcels >= minimum:
            percent = tier
    return total_cents - total_cents * percent // 100


def quote_cents(distance_km, weight_kg, monthly_parcels=0):
    """Return the net price of one parcel for a customer.

    The gross price is the zone rate for the distance and weight, and the
    volume discount for the customer's monthly parcels is then applied to it.
    A customer with no history is assumed to ship 0 parcels a month.

    Args:
        distance_km: The distance in km, a number that is not negative.
        weight_kg: The charge weight in kg, a number above 0.
        monthly_parcels: Parcels shipped per month. Defaults to 0.

    Returns:
        The net price in cents.

    Raises:
        ValueError: If any argument is outside the range of the functions
            that it is passed to.

    >>> quote_cents(30, 1)
    500
    >>> quote_cents(120, 2, 100)
    741
    """
    zone = zone_for_distance(distance_km)
    gross = zone_rate_cents(zone, weight_kg)
    return apply_volume_discount(gross, monthly_parcels)
