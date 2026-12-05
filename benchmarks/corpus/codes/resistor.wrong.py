"""Resistor colour bands: names, values, tolerances and display text.

Colour names are English words and are matched without regard to case.
"""

_DIGITS = ("black", "brown", "red", "orange", "yellow", "green", "blue",
           "violet", "grey", "white")
_TOLERANCES = {"brown": 1.0, "red": 2.0, "green": 0.5, "blue": 0.25,
               "violet": 0.1, "grey": 0.05, "gold": 5.0, "silver": 10.0}


def color_digit(name):
    """Return the digit that a colour band stands for.

    The colours run from black for 0 to white for 9 in the order black, brown,
    red, orange, yellow, green, blue, violet, grey and white. The spelling
    "gray" is accepted as another name for grey. Gold and silver are not
    digits.

    Args:
        name: The colour name, in any case.

    Returns:
        The digit as an int from 0 to 9.

    Raises:
        ValueError: If the name is not one of the ten digit colours.

    >>> color_digit("Orange")
    3
    >>> color_digit("gray")
    8
    """
    key = name.strip().lower()
    if key == "gray":
        key = "grey"
    if key not in _DIGITS:
        raise ValueError("not a digit colour: %r" % (name,))
    return _DIGITS.index(key)


def resistor_ohms(band1, band2, multiplier):
    """Compute the resistance of a three band resistor in ohms.

    The first two bands give the two digits of a number, and the third band
    gives the power of ten that the number is multiplied by, so a multiplier
    of red means 100. All three bands must be digit colours.

    Args:
        band1: Colour name of the first digit.
        band2: Colour name of the second digit.
        multiplier: Colour name whose digit is the power of ten.

    Returns:
        The resistance as an int number of ohms.

    Raises:
        ValueError: If a band is not a digit colour.

    >>> resistor_ohms("yellow", "violet", "red")
    4700
    >>> resistor_ohms("brown", "black", "black")
    10
    """
    number = color_digit(band1) * 10 + color_digit(band2)
    return number * 10 ** color_digit(multiplier)


def tolerance_percent(name):
    """Return the tolerance that a tolerance band colour stands for.

    The values in percent are brown 1, red 2, green 0.5, blue 0.25, violet
    0.1, grey 0.05, gold 5 and silver 10. A resistor with no tolerance band
    is 20 percent, which is the answer for the name "none".

    Args:
        name: The colour name or "none", in any case.

    Returns:
        The tolerance in percent as a float.

    Raises:
        ValueError: If the name has no tolerance value.

    >>> tolerance_percent("Gold")
    5.0
    >>> tolerance_percent("none")
    20.0
    """
    key = name.strip().lower()
    if key == "none":
        return 20.0
    if key not in _TOLERANCES:
        raise ValueError("not a tolerance colour: %r" % (name,))
    return _TOLERANCES[key]


def format_ohms(ohms):
    """Write a resistance in short form with a unit letter.

    Below 1000 the number is written as it is. From 1000 up to 999999 it is in
    thousands with the letter "k", and from 1000000 up it is in millions with
    "M". The scaled value has at most one decimal place, cut off (rounded
    down) and never rounded up, and a decimal of 0 is left out.

    Args:
        ohms: The resistance, an int that is not negative.

    Returns:
        The text, for example "470", "4.7k" or "2.2M".

    Raises:
        ValueError: If ohms is negative.

    >>> format_ohms(4700)
    '4.7k'
    >>> format_ohms(470)
    '470'
    """
    if ohms < 0:
        raise ValueError("ohms must not be negative")
    if ohms < 1000:
        return str(ohms)
    divisor, unit = (1000, "k") if ohms < 1000000 else (1000000, "M")
    whole, tenth = divmod((ohms * 10 + divisor // 2) // divisor, 10)
    return "%d%s%s" % (whole, ".%d" % tenth if tenth else "", unit)
