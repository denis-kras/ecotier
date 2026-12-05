"""Vehicle licence plates in two British layouts, plus serial counters.

The current layout is two letters, two digits and three letters ("AB12 CDE").
The older prefix layout is a letter, one to three digits and three letters
("A123 BCD").
"""


def _compact(text):
    return text.replace(" ", "").replace("-", "").upper()


def _shape(compact):
    return "".join("L" if c.isascii() and c.isalpha() else
                   "D" if c.isascii() and c.isdigit() else "?" for c in compact)


def classify_plate(text):
    """Say which layout a plate is written in.

    Spaces, hyphens and letter case are ignored. A plate with two letters,
    two digits and three letters is "current". A plate with one letter, then
    one to three digits, then three letters is "prefix". Everything else,
    including the empty text, is "unknown".

    Args:
        text: The plate as typed.

    Returns:
        One of "current", "prefix" and "unknown".

    >>> classify_plate("ab12 cde")
    'current'
    >>> classify_plate("A123 BCD")
    'prefix'
    """
    shape = _shape(_compact(text))
    if shape == "LLDDLLL":
        return "current"
    if shape in ("LDLLL", "LDDLLL", "LDDDLLL"):
        return "prefix"
    return "unknown"


def normalize_plate(text):
    """Write a plate in its standard printed form.

    The text is upper case with spaces and hyphens removed. A current plate
    then gets one space after its fourth character, and a prefix plate gets
    one space before its last three letters. An unknown plate gets no space.

    Args:
        text: The plate as typed.

    Returns:
        The standard form of the plate.

    >>> normalize_plate("ab12-cde")
    'AB12 CDE'
    >>> normalize_plate("a 123 bcd")
    'A123 BCD'
    """
    compact = _compact(text)
    if classify_plate(compact) == "unknown":
        return compact
    return compact[:-3] + " " + compact[-3:]


def plate_year(plate):
    """Return the year in which a current plate's age number starts.

    The age number is the two digits in the middle. Numbers 0 to 49 start in
    March of 2000 plus the number, and numbers 50 to 99 start in September
    of 2000 plus the number minus 50. So 12 and 62 both give 2012, and 50
    gives 2000.

    Args:
        plate: A plate in the current layout, with or without a space.

    Returns:
        The starting year as an int.

    Raises:
        ValueError: If the plate is not in the current layout.

    >>> plate_year("AB12 CDE")
    2012
    >>> plate_year("xy62zzz")
    2012
    """
    compact = _compact(plate)
    if classify_plate(compact) != "current":
        raise ValueError("not a current plate: %r" % (plate,))
    number = int(compact[2:4])
    return 2000 + number if number <= 50 else 2000 + number - 50


def next_serial(serial):
    """Return the serial that comes after the given one.

    A serial is made of capital letters and digits. The last character goes
    up by one: a digit goes from 9 to 0 and a letter from Z to A, and that
    wrap carries into the character on its left.

    Args:
        serial: A non-empty string of capital ASCII letters and digits.

    Returns:
        The next serial, with the same length.

    Raises:
        ValueError: If serial is empty or has any other character.
        OverflowError: If every character is at its last value, such as "Z9".

    >>> next_serial("AB19")
    'AB20'
    >>> next_serial("AZ99")
    'BA00'
    """
    ok = all(c.isascii() and (c.isdigit() or c.isupper()) for c in serial)
    if not serial or not ok:
        raise ValueError("serial must be capital letters and digits")
    chars = list(serial)
    for i in range(len(chars) - 1, -1, -1):
        last = "9" if chars[i].isdigit() else "Z"
        if chars[i] != last:
            chars[i] = chr(ord(chars[i]) + 1)
            return "".join(chars)
        chars[i] = "0" if last == "9" else "A"
    raise OverflowError("serial is at its highest value")
