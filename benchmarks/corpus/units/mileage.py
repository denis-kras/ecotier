"""Fuel economy conversions and simple trip arithmetic.

Distances are in kilometers, fuel in litres and money in whole cents. The
functions are pure and never look up prices.
"""
import math


def mpg_us_to_l_per_100km(mpg):
    """Convert US miles per gallon to litres per 100 km.

    The result is 235.215 divided by mpg, rounded to 1 decimal.

    Args:
        mpg: Fuel economy in US miles per gallon, a positive number.

    Returns:
        The consumption in litres per 100 km as a float.

    Raises:
        ValueError: If mpg is zero or negative.

    >>> mpg_us_to_l_per_100km(30)
    7.8
    >>> mpg_us_to_l_per_100km(23.5215)
    10.0
    """
    if mpg <= 0:
        raise ValueError("mpg must be positive")
    return round(235.215 / mpg, 1)


def l_per_100km_to_mpg_imperial(litres_per_100km):
    """Convert litres per 100 km to imperial miles per gallon.

    The result is 282.481 divided by the consumption, rounded to 1 decimal.
    Imperial gallons are about 20 percent bigger than US gallons.

    Args:
        litres_per_100km: Consumption in litres per 100 km, a positive number.

    Returns:
        The fuel economy in imperial miles per gallon as a float.

    Raises:
        ValueError: If litres_per_100km is zero or negative.

    >>> l_per_100km_to_mpg_imperial(8)
    35.3
    >>> l_per_100km_to_mpg_imperial(10)
    28.2
    """
    if litres_per_100km <= 0:
        raise ValueError("consumption must be positive")
    return round(282.481 / litres_per_100km, 1)


def trip_fuel_cost_cents(distance_km, litres_per_100km, price_cents_per_litre):
    """Return what the fuel for a trip costs, in whole cents.

    The exact cost is distance / 100 * consumption * price. It is rounded up
    to the next whole cent, so a fraction of a cent is always charged as a
    full cent; an exact whole number of cents is not changed.

    Args:
        distance_km: Trip length in kilometers, not negative.
        litres_per_100km: Consumption in litres per 100 km, not negative.
        price_cents_per_litre: Price of one litre in cents, not negative.

    Returns:
        The cost in cents as an int.

    Raises:
        ValueError: If any argument is negative.

    >>> trip_fuel_cost_cents(100, 8, 150)
    1200
    >>> trip_fuel_cost_cents(0, 8, 150)
    0
    """
    if distance_km < 0 or litres_per_100km < 0 or price_cents_per_litre < 0:
        raise ValueError("arguments must not be negative")
    return math.ceil(distance_km * litres_per_100km * price_cents_per_litre / 100)


def range_remaining_km(tank_litres, reserve_litres, litres_per_100km):
    """Estimate how far a car can still drive before it hits the reserve.

    The usable fuel is the tank content minus the reserve, and never less than
    zero. The range is the usable fuel divided by the consumption, times 100,
    rounded down to a whole kilometer.

    Args:
        tank_litres: Fuel in the tank in litres, not negative.
        reserve_litres: Fuel that must stay in the tank, not negative.
        litres_per_100km: Consumption in litres per 100 km, a positive number.

    Returns:
        The range in whole kilometers as an int.

    Raises:
        ValueError: If a litres argument is negative or the consumption is not
            positive.

    >>> range_remaining_km(40, 5, 7)
    500
    >>> range_remaining_km(3, 5, 7)
    0
    """
    if tank_litres < 0 or reserve_litres < 0:
        raise ValueError("litres must not be negative")
    if litres_per_100km <= 0:
        raise ValueError("consumption must be positive")
    usable = max(tank_litres - reserve_litres, 0)
    return int(usable * 100 // litres_per_100km)
