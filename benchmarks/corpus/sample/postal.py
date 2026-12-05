"""Postal codes in the four-digits-two-letters format, such as 2511 CV.

The first digit is never 0 and the letter pairs SA, SD and SS are not used.
"""

import os.path
import re

_CODE = re.compile(r"^([1-9][0-9]{3}) ?([A-Z]{2})$")
_RESERVED = {"SA", "SD", "SS"}
_REGIONS = ((1, 2, "west"), (3, 4, "centre"), (5, 6, "south"), (7, 9, "north-east"))


def _split(text):
    """Return (digits, letters) for a valid upper case code, or None."""
    match = _CODE.match(text.upper())
    if match is None or match.group(2) in _RESERVED:
        return None
    return match.group(1), match.group(2)


def is_valid_postcode(text):
    """Tell whether a text is a valid postal code.

    A valid code has four digits (the first is not 0), an optional single
    space and two letters in either case. The letter pairs SA, SD and SS are
    not valid. Surrounding whitespace is ignored.

    Args:
        text: The text to check.

    Returns:
        True for a valid code and False otherwise.

    >>> is_valid_postcode("2511 CV")
    True
    >>> is_valid_postcode("0123 AB")
    False
    """
    return _split(text.strip()) is not None


def normalize_postcode(text):
    """Return a postal code in its standard written form.

    The standard form is four digits, one space and two upper case letters,
    for example "2511 CV". The input may have lower case letters, no space
    between the digits and the letters, and surrounding whitespace, which is
    ignored.

    Args:
        text: A valid postal code in any of those spellings.

    Returns:
        The code in standard form.

    Raises:
        ValueError: If the text is not a valid postal code.

    >>> normalize_postcode("2511cv")
    '2511 CV'
    >>> normalize_postcode("3011 ab")
    '3011 AB'
    """
    parts = _split(text.strip())
    if parts is None:
        raise ValueError("not a postal code: " + repr(text))
    return " ".join(parts)


def region_of(code):
    """Return the region that a postal code belongs to.

    The region follows from the first digit: 1 and 2 are "west", 3 and 4 are
    "centre", 5 and 6 are "south" and 7 to 9 are "north-east". Surrounding
    whitespace is ignored.

    Args:
        code: A valid postal code.

    Returns:
        The region name as a string.

    Raises:
        ValueError: If the code is not valid.

    >>> region_of("2511 CV")
    'west'
    >>> region_of("9712 XY")
    'north-east'
    """
    parts = _split(code.strip())
    if parts is None:
        raise ValueError("not a postal code: " + repr(code))
    first = int(parts[0][0])
    return next(name for low, high, name in _REGIONS if low <= first <= high)


def zone_distance(a, b):
    """Return how far apart two postal codes are, as a zone from 0 to 4.

    Only the four digits count and the letters are ignored. The zone is 0 when
    all four digits are equal, 1 when only the first three are equal, 2 when
    only the first two are equal, 3 when only the first digit is equal and 4
    when the first digits differ.

    Args:
        a: A valid postal code.
        b: A valid postal code.

    Returns:
        The zone as an int from 0 to 4.

    Raises:
        ValueError: If either code is not valid.

    >>> zone_distance("2511 CV", "2511 AB")
    0
    >>> zone_distance("2511 CV", "3011 AB")
    4
    """
    digits = []
    for code in (a, b):
        parts = _split(code.strip())
        if parts is None:
            raise ValueError("not a postal code: " + repr(code))
        digits.append(parts[0])
    return 4 - len(os.path.commonprefix(digits))
