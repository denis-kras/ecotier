"""Formatting numbers for reports: rounding, percentages and short forms.

All functions are pure and locale independent. Text uses a dot as the
decimal separator and never adds thousands separators except where noted.
"""

import math
from decimal import ROUND_HALF_UP, Decimal


def round_half_up(x, places=0):
    """Round a number so that exact halves move away from zero.

    The number is converted through its shortest text form first, so 2.675
    is treated as exactly 2.675 and rounds to 2.68 at 2 places. A negative
    number of places rounds to tens, hundreds and so on.

    Args:
        x: The number to round.
        places: Decimal places to keep, an int that may be negative.
            Defaults to 0.

    Returns:
        The rounded number as a float.

    >>> round_half_up(2.5)
    3.0
    >>> round_half_up(-1.005, 2)
    -1.01
    """
    quantum = Decimal(1).scaleb(-places)
    return float(Decimal(str(x)).quantize(quantum, rounding=ROUND_HALF_UP))


def percent_text(part, whole, places=1):
    """Format part as a percentage of whole, with a percent sign.

    The text is part / whole * 100 shown with exactly the given number of
    decimals, followed by "%". Rounding follows Python's format rules.

    Args:
        part: The share, a number.
        whole: The total it is compared with, a number that is not 0.
        places: Decimals to show, an int from 0 up. Defaults to 1.

    Returns:
        A string such as "12.5%".

    Raises:
        ValueError: If whole is 0 or places is negative.

    >>> percent_text(1, 8)
    '12.5%'
    >>> percent_text(2, 3, 0)
    '67%'
    """
    if whole == 0 or places < 0:
        raise ValueError("whole must not be 0 and places not negative")
    return f"{part / whole * 100:.{places}f}%"


def compact_number(n):
    """Write a whole number in a short form with a K, M or B suffix.

    K is one thousand, M is one million and B is one billion
    (1,000,000,000). The size of the suffix is chosen from the absolute
    value, at 1000, 1000000 and 1000000000 and above. The scaled number
    is shown with one decimal, and a trailing ".0" is dropped. Numbers
    below 1000 in size are written in full. A negative number keeps its
    minus sign in front.

    Args:
        n: An int.

    Returns:
        A string such as "1.5K".

    >>> compact_number(1500)
    '1.5K'
    >>> compact_number(-2500000)
    '-2.5M'
    """
    sign = "-" if n < 0 else ""
    size = abs(n)
    for limit, suffix in ((10 ** 8, "B"), (10 ** 6, "M"), (10 ** 3, "K")):
        if size >= limit:
            text = f"{size / limit:.1f}"
            if text.endswith(".0"):
                text = text[:-2]
            return sign + text + suffix
    return f"{n}"


def significant_figures(x, digits):
    """Round a number to a count of significant figures.

    The result keeps the given number of digits starting from the first
    non-zero digit, rounded with Python's round. Zero stays 0.0.

    Args:
        x: The number to round.
        digits: How many significant digits to keep, a positive int.

    Returns:
        The rounded number as a float.

    Raises:
        ValueError: If digits is below 1.

    >>> significant_figures(123456, 2)
    120000.0
    >>> significant_figures(3.14159, 3)
    3.14
    """
    if digits < 1:
        raise ValueError("digits must be at least 1")
    if x == 0:
        return 0.0
    exponent = math.floor(math.log10(abs(x)))
    return float(round(x, digits - 1 - exponent))
