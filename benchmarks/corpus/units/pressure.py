"""Pressure units and a few pressure checks for cars and weather.

Pressures are numbers. Altitudes use the international standard atmosphere
and everything is a pure calculation.
"""


def psi_to_kpa(psi, digits=2):
    """Convert pounds per square inch to kilopascals.

    One psi is 6.894757 kPa. The result is rounded to the given number of
    decimals with Python's round and defaults to 2 decimals.

    Args:
        psi: Pressure in psi, not negative.
        digits: Decimals to keep, an int that is not negative. Defaults to 2.

    Returns:
        The pressure in kPa as a float.

    Raises:
        ValueError: If psi or digits is negative.

    >>> psi_to_kpa(10)
    68.95
    >>> psi_to_kpa(0)
    0.0
    """
    if psi < 0 or digits < 0:
        raise ValueError("psi and digits must not be negative")
    return round(psi * 6.894757, digits)


def bar_to_atm(bar):
    """Convert bar to standard atmospheres.

    One standard atmosphere is 1.01325 bar, so the result is bar divided by
    1.01325, rounded to 4 decimals.

    Args:
        bar: Pressure in bar, not negative.

    Returns:
        The pressure in atmospheres as a float.

    Raises:
        ValueError: If bar is negative.

    >>> bar_to_atm(1.01325)
    1.0
    >>> bar_to_atm(0)
    0.0
    """
    if bar < 0:
        raise ValueError("bar must not be negative")
    return round(bar / 1.01325, 4)


def altitude_pressure_hpa(meters):
    """Return the standard air pressure in hPa at an altitude.

    The pressure is 1013.25 * (1 - 2.25577e-5 * h) ** 5.25588 for an altitude
    of h meters, rounded to 1 decimal. The formula holds from sea level (0)
    up to and including 11000 meters; any other altitude is rejected.

    Args:
        meters: Altitude in meters, from 0 to 11000.

    Returns:
        The pressure in hPa as a float.

    Raises:
        ValueError: If meters is below 0 or above 11000.

    >>> altitude_pressure_hpa(1000)
    898.7
    >>> altitude_pressure_hpa(5500)
    505.1
    """
    if meters < 0 or meters > 11000:
        raise ValueError("altitude must be from 0 to 11000 meters")
    return round(1013.25 * (1 - 2.25577e-5 * meters) ** 5.25588, 1)


def tire_status(psi, target_psi, tolerance=2.0):
    """Judge a tire pressure against its target.

    The tire is "low" when the pressure is below target minus tolerance, and
    "high" when it is above target plus tolerance. Exactly on either limit it
    is still "ok", and so is everything between. The tolerance defaults to
    2.0 psi.

    Args:
        psi: Measured pressure in psi.
        target_psi: Wanted pressure in psi.
        tolerance: Allowed deviation in psi, not negative. Defaults to 2.0.

    Returns:
        One of "low", "ok" and "high".

    Raises:
        ValueError: If tolerance is negative.

    >>> tire_status(28, 32)
    'low'
    >>> tire_status(33.5, 32)
    'ok'
    """
    if tolerance < 0:
        raise ValueError("tolerance must not be negative")
    if psi < target_psi - tolerance:
        return "low"
    if psi > target_psi + tolerance:
        return "high"
    return "ok"
