"""Luhn checksums for card-style numbers held as digit strings.

Numbers are strings of ASCII digits, optionally with spaces or hyphens.
"""


def _weighted_sum(digits, double_first):
    total = 0
    for index, char in enumerate(reversed(digits)):
        value = int(char)
        if index % 2 == (0 if double_first else 1):
            value = value * 2 - 9 if value > 4 else value * 2
        total += value
    return total


def luhn_check_digit(payload):
    """Return the Luhn check digit that must follow a payload.

    Counting from the rightmost payload digit, that digit and every second
    digit after it are doubled, and a doubled value above 9 has 9 subtracted.
    The check digit is the amount that brings the sum up to the next multiple
    of 10, so it is 0 when the sum is already a multiple of 10.

    Args:
        payload: A non-empty string of digits, without the check digit.

    Returns:
        The check digit as an int from 0 to 9.

    Raises:
        ValueError: If payload is empty or has a character that is not a digit.

    >>> luhn_check_digit("7992739871")
    3
    >>> luhn_check_digit("1234")
    4
    """
    if not payload or not (payload.isascii() and payload.isdigit()):
        raise ValueError("payload must be a non-empty string of digits")
    return (10 - _weighted_sum(payload, True) % 10) % 10


def luhn_valid(number):
    """Tell whether a full number, check digit included, passes the Luhn test.

    Spaces and hyphens are ignored. The number passes when the sum, doubling
    every second digit from the second rightmost one, is a multiple of 10.
    Anything else gives False instead of an error: an empty text, a single
    digit, or a text with any other character.

    Args:
        number: The text to test.

    Returns:
        True when the number is valid and False otherwise.

    >>> luhn_valid("79927398713")
    True
    >>> luhn_valid("4539 1488 0343 6467")
    True
    """
    digits = number.replace(" ", "").replace("-", "")
    if len(digits) < 2 or not (digits.isascii() and digits.isdigit()):
        return False
    return _weighted_sum(digits, False) % 10 == 0


def luhn_mask(number, keep=4):
    """Hide all but the last digits of a number with asterisks.

    The last keep digits are left as they are and every earlier digit becomes
    "*". Characters that are not digits stay in place and are not counted.
    When keep is at least the number of digits the text is unchanged, and a
    keep of 0 masks every digit.

    Args:
        number: The text to mask.
        keep: How many digits to leave visible. Defaults to 4.

    Returns:
        The masked text, as long as the input.

    Raises:
        ValueError: If keep is negative.

    >>> luhn_mask("4539 1488 0343 6467")
    '**** **** **** 6467'
    >>> luhn_mask("123456", keep=2)
    '****56'
    """
    if keep < 0:
        raise ValueError("keep must not be negative")
    out = []
    seen = 0
    for char in reversed(number):
        seen += char.isdigit()
        out.append("*" if char.isdigit() and seen > keep else char)
    return "".join(reversed(out))


def luhn_group(number, size=4):
    """Write the digits of a number in blocks separated by single spaces.

    Spaces and hyphens in the input are dropped first. Blocks are filled from
    the left, so only the last block can be shorter than size. An empty number
    gives an empty string.

    Args:
        number: A text of digits, possibly with spaces or hyphens.
        size: Digits per block, at least 1. Defaults to 4.

    Returns:
        The grouped text.

    Raises:
        ValueError: If size is below 1 or a character other than a digit,
            space or hyphen is present.

    >>> luhn_group("4539148803436467")
    '4539 1488 0343 6467'
    >>> luhn_group("1234567", size=3)
    '123 456 7'
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    digits = number.replace(" ", "").replace("-", "")
    if digits and not (digits.isascii() and digits.isdigit()):
        raise ValueError("number may only contain digits, spaces and hyphens")
    return " ".join(digits[i:i + size] for i in range(0, len(digits), size))
