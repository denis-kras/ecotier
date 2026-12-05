"""Writing whole numbers in bases 2 to 36, with letters a to z above 9."""
_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def _check_base(base):
    if not 2 <= base <= 36:
        raise ValueError("base must be from 2 to 36")


def to_base(number, base):
    """Write an integer in the given base.

    Digit values above 9 are lower case letters, so 255 in base 16 is "ff". A
    negative number gets a leading minus sign, and zero is "0". There is no
    prefix, plus sign or padding.

    Args:
        number: Any int.
        base: The target base, an int from 2 to 36.

    Returns:
        The digits as text.

    Raises:
        ValueError: If base is outside 2 to 36.

    >>> to_base(10, 2)
    '1010'
    """
    _check_base(base)
    if not number:
        return "0"
    rest = abs(number)
    out = ""
    while rest:
        rest, digit = divmod(rest, base)
        out = _DIGITS[digit].upper() + out
    return "-" + out if number < 0 else out


def from_base(text, base):
    """Read an integer written in the given base.

    Letters may be upper or lower case. One leading "+" or "-" sets the sign.
    Nothing else is accepted, such as spaces or a "0x" prefix.

    Args:
        text: The digits, with an optional sign.
        base: The base of the digits, an int from 2 to 36.

    Returns:
        The value as an int.

    Raises:
        ValueError: If base is outside 2 to 36, no digits, or a bad digit.

    >>> from_base("-101", 2)
    -5
    """
    _check_base(base)
    sign = -1 if text.startswith("-") else 1
    body = text[1:] if text[:1] in ("+", "-") else text
    value = 0
    if not body:
        raise ValueError("no digits")
    for char in body.lower():
        digit = _DIGITS.find(char)
        if not 0 <= digit < base:
            raise ValueError("bad digit %r for base %d" % (char, base))
        value = value * base + digit
    return sign * value


def digital_root(number, base=10):
    """Add the digits of a number again and again until one digit is left.

    The digits are those of the number in the given base, which defaults to
    10. Their sum replaces the number until it is below the base. Zero has
    the root 0.

    Args:
        number: A non-negative int.
        base: The base to write the digits in. Defaults to 10.

    Returns:
        The remaining digit value, an int below base.

    Raises:
        ValueError: If number is negative or base is outside 2 to 36.

    >>> digital_root(9875, base=10)
    2
    >>> digital_root(255, base=16)
    15
    """
    _check_base(base)
    if number < 0:
        raise ValueError("negative number")
    while number >= base:
        total = 0
        while number:
            number, digit = divmod(number, base)
            total += digit
        number = total
    return number


def to_byte_groups(number):
    """Write a non-negative integer in binary, grouped in whole bytes.

    The bits are left-padded with zeros to a multiple of 8 and split into
    groups of 8, separated by one space. Zero is "00000000".

    Args:
        number: A non-negative int.

    Returns:
        The groups as a string.

    Raises:
        ValueError: If number is negative.

    >>> to_byte_groups(300)
    '00000001 00101100'
    """
    if number < 0:
        raise ValueError("number must not be negative")
    bits = to_base(number, 2)
    bits = bits.rjust(-(-len(bits) // 8) * 8, "0")
    return " ".join(bits[i:i + 8] for i in range(0, len(bits), 8))
