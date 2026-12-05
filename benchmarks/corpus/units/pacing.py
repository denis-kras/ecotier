"""Speed and running pace conversions.

Pace is text in the form "m:ss" meaning minutes and seconds per kilometer.
Speeds are in km/h. All functions are pure.
"""
import math


def knots_to_kmh(knots):
    """Convert knots to kilometers per hour.

    One knot is 1.852 km/h. The result is rounded to 1 decimal with Python's
    round.

    Args:
        knots: Speed in knots, not negative.

    Returns:
        The speed in km/h as a float.

    Raises:
        ValueError: If knots is negative.

    >>> knots_to_kmh(10)
    18.5
    >>> knots_to_kmh(0)
    0.0
    """
    if knots < 0:
        raise ValueError("knots must not be negative")
    return round(knots * 1.852, 1)


def _pace_seconds(pace):
    """Read "m:ss" as a number of seconds per kilometer (private helper)."""
    minutes, sep, seconds = pace.partition(":")
    if not sep or not minutes.isdigit() or not seconds.isdigit() or len(seconds) != 2:
        raise ValueError("pace must look like m:ss")
    if int(seconds) > 59:
        raise ValueError("seconds must be below 60")
    total = int(minutes) * 60 + int(seconds)
    if total == 0:
        raise ValueError("pace must be above zero")
    return total


def pace_to_speed_kmh(pace):
    """Convert a running pace per kilometer into a speed in km/h.

    The speed is 3600 divided by the seconds per kilometer, rounded to 2
    decimals with Python's round.

    Args:
        pace: Text "m:ss" with a whole number of minutes and exactly two digits
            of seconds from 00 to 59. It must not be 0:00.

    Returns:
        The speed in km/h as a float.

    Raises:
        ValueError: If the pace is not in that form or is zero.

    >>> pace_to_speed_kmh("5:00")
    12.0
    >>> pace_to_speed_kmh("6:30")
    9.23
    """
    return round(3600 / _pace_seconds(pace), 2)


def split_time(total_seconds):
    """Format a number of seconds as h:mm:ss.

    Hours are written without leading zeros and are not limited, so 100000
    seconds is "27:46:40". Minutes and seconds always have two digits.

    Args:
        total_seconds: Duration in whole seconds, an int that is not negative.

    Returns:
        The formatted text.

    Raises:
        ValueError: If total_seconds is negative.

    >>> split_time(3725)
    '1:02:05'
    >>> split_time(59)
    '0:00:59'
    """
    if total_seconds < 0:
        raise ValueError("total_seconds must not be negative")
    hours, rest = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{seconds:02d}"


def race_finish_seconds(pace, distance_km):
    """Predict a finishing time from a steady pace.

    The time is the pace in seconds per kilometer times the distance,
    rounded to the nearest whole second; exactly half a second is rounded up.

    Args:
        pace: Text "m:ss" as accepted by pace_to_speed_kmh.
        distance_km: Race distance in kilometers, a positive number.

    Returns:
        The finishing time in seconds as an int.

    Raises:
        ValueError: If the pace is invalid or the distance is not positive.

    >>> race_finish_seconds("5:00", 10)
    3000
    >>> race_finish_seconds("4:30", 42.195)
    11393
    """
    if distance_km <= 0:
        raise ValueError("distance must be positive")
    return math.floor(_pace_seconds(pace) * distance_km + 0.5)
