"""Roman numerals from 1 to 3999, written in the standard subtractive form.

The symbols are I, V, X, L, C, D and M. Nothing here keeps state.
"""

_TABLE = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
    (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
    (5, "V"), (4, "IV"), (1, "I"),
]


def to_roman(number):
    """Write a whole number as an upper case Roman numeral.

    The number must lie between 1 and 3999, both ends included. The standard
    subtractive pairs are used, so 4 is "IV" and 1994 is "MCMXCIV", and no
    symbol is repeated more than three times in a row.

    Args:
        number: An int from 1 to 3999.

    Returns:
        The numeral as a string of upper case letters.

    Raises:
        ValueError: If number is below 1 or above 3999.

    >>> to_roman(1994)
    'MCMXCIV'
    >>> to_roman(3888)
    'MMMDCCCLXXXVIII'
    """
    if not 1 <= number <= 3999:
        raise ValueError("number must be from 1 to 3999")
    parts = []
    for value, symbol in _TABLE:
        count, number = divmod(number, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(text):
    """Read a Roman numeral and return its value.

    Letters may be in upper or lower case. Only the canonical spelling that
    to_roman would produce is accepted, so "IIII", "VX" and "IC" are errors,
    and so are the empty string and any text with other characters.

    Args:
        text: The numeral, in either case.

    Returns:
        The value as an int from 1 to 3999.

    Raises:
        ValueError: If text is not a canonical Roman numeral.

    >>> from_roman("MCMXCIV")
    1994
    >>> from_roman("xlii")
    42
    """
    letters = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    upper = text.upper()
    if not upper or any(ch not in letters for ch in upper):
        raise ValueError("not a Roman numeral: %r" % text)
    total = 0
    for here, after in zip(upper, upper[1:] + " "):
        step = letters[here]
        total += -step if letters.get(after, 0) > step else step
    if total < 1 or total > 3999 or to_roman(total) != upper:
        raise ValueError("not a canonical Roman numeral: %r" % text)
    return total


def roman_sum(numerals):
    """Add up several Roman numerals and write the total as a numeral.

    Each item is read as by from_roman, so lower case is accepted. An empty
    list has no numeral, because zero cannot be written, and the same holds
    for a total above 3999.

    Args:
        numerals: A list of Roman numeral strings.

    Returns:
        The total as an upper case Roman numeral.

    Raises:
        ValueError: If an item is not a canonical numeral, or the total is
            below 1 or above 3999.

    >>> roman_sum(["XIV", "xxvi"])
    'XL'
    >>> roman_sum(["MMM", "DCCC"])
    'MMMDCCC'
    """
    return to_roman(sum(from_roman(item) for item in numerals))


def roman_century(year):
    """Name the century of a year as a Roman numeral.

    Centuries are counted from 1 and the last year of a century belongs to it.
    Years 1 to 100 are century "I", years 101 to 200 are "II", and the year
    2000 is still in century "XX" while 2001 starts "XXI".

    Args:
        year: A positive int, the calendar year (AD).

    Returns:
        The century as an upper case Roman numeral.

    Raises:
        ValueError: If year is below 1 or its century is above 3999.

    >>> roman_century(1066)
    'XI'
    >>> roman_century(1999)
    'XX'
    """
    if year < 1:
        raise ValueError("year must be positive")
    return to_roman((year + 99) // 100)
