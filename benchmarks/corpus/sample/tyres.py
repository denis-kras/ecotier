"""Tyre size codes such as 205/55R16 and the numbers that follow from them.

A size code gives the section width in millimetres, the aspect ratio (the
sidewall height as a percentage of the width) and the rim diameter in inches.
"""

import re

_SIZE = re.compile(r"^(\d{3})/(\d{2})R(\d{2})$")
_RATINGS = {"Q": 160, "R": 170, "S": 180, "T": 190, "H": 210, "V": 240, "W": 270, "Y": 300}


def parse_tyre(size):
    """Split a tyre size code into its three numbers.

    The code is three digits of width, a slash, two digits of aspect ratio, the
    letter R and two digits of rim size, for example "205/55R16". Surrounding
    whitespace is ignored and the letter R may be lower case.

    Args:
        size: The size code as a string.

    Returns:
        A tuple (width_mm, aspect_pct, rim_in) of three ints.

    Raises:
        ValueError: If the code does not have that shape.

    >>> parse_tyre("205/55R16")
    (205, 55, 16)
    >>> parse_tyre(" 225/45r17 ")
    (225, 45, 17)
    """
    match = _SIZE.match(size.strip().upper())
    if match is None:
        raise ValueError("not a tyre size: " + repr(size))
    return tuple(int(part) for part in match.groups())


def sidewall_mm(width_mm, aspect_pct):
    """Return the sidewall height of a tyre in millimetres.

    The height is the width times the aspect ratio divided by 100, rounded to
    the nearest whole millimetre. A value exactly halfway between two whole
    millimetres is rounded up.

    Args:
        width_mm: Section width in millimetres, a positive int.
        aspect_pct: Aspect ratio in percent, a positive int.

    Returns:
        The sidewall height as an int.

    >>> sidewall_mm(225, 45)
    101
    >>> sidewall_mm(200, 50)
    100
    """
    return (width_mm * aspect_pct + 50) // 100


def overall_diameter_mm(width_mm, aspect_pct, rim_in):
    """Return the overall diameter of the tyre in millimetres.

    The diameter is the rim diameter (1 inch is 25.4 mm) plus two sidewalls,
    rounded to the nearest whole millimetre with halves rounded up. The
    sidewall height is not rounded before it is added.

    Args:
        width_mm: Section width in millimetres, a positive int.
        aspect_pct: Aspect ratio in percent, a positive int.
        rim_in: Rim diameter in inches, a positive int.

    Returns:
        The overall diameter as an int.

    >>> overall_diameter_mm(205, 55, 16)
    632
    >>> overall_diameter_mm(195, 65, 15)
    635
    """
    hundredths = rim_in * 2540 + 2 * width_mm * aspect_pct
    return (hundredths + 50) // 100


def max_speed_kmh(rating):
    """Return the top speed in km/h that a speed rating letter allows.

    The ratings are Q 160, R 170, S 180, T 190, H 210, V 240, W 270 and Y 300.
    The letter is case-insensitive and surrounding whitespace is ignored. An
    unknown rating gives None.

    Args:
        rating: The speed rating letter as a string.

    Returns:
        The top speed as an int, or None for an unknown rating.

    >>> max_speed_kmh("H")
    210
    >>> max_speed_kmh("Z") is None
    True
    """
    return _RATINGS.get(rating.strip().upper())
