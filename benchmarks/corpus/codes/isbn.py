"""ISBN-10 and EAN-13 check digits for book and product numbers.

Numbers are text. Hyphens and spaces are layout only and are ignored where a
function says so.
"""


def _clean(text):
    return text.replace("-", "").replace(" ", "")


def isbn10_check_digit(first9):
    """Return the check character that completes a nine digit ISBN-10 stem.

    The nine digits are weighted 10, 9, 8 down to 2 from the left. The check
    value is what must be added to the weighted sum to reach a multiple of 11.
    A value of 10 is written as the capital letter "X" and a value of 11 (a
    sum that is already a multiple of 11) is written as "0".

    Args:
        first9: Exactly nine digits, with no hyphens or spaces.

    Returns:
        A one character string: "0" to "9" or "X".

    Raises:
        ValueError: If first9 is not exactly nine digits.

    >>> isbn10_check_digit("030640615")
    '2'
    >>> isbn10_check_digit("080442957")
    'X'
    """
    if len(first9) != 9 or not (first9.isascii() and first9.isdigit()):
        raise ValueError("first9 must be exactly nine digits")
    total = sum(int(ch) * (10 - i) for i, ch in enumerate(first9))
    value = (11 - total % 11) % 11
    return "X" if value == 10 else str(value)


def isbn10_valid(text):
    """Tell whether a text is a well formed ISBN-10 with a correct check digit.

    Hyphens and spaces are ignored. What remains must be nine digits followed
    by one check character, which is a digit, "X" or lowercase "x". Both
    spellings of the letter stand for the value 10. Any other text is simply
    not valid, so the result is False and no error is raised.

    Args:
        text: The candidate ISBN-10.

    Returns:
        True when the text is a valid ISBN-10 and False otherwise.

    >>> isbn10_valid("0-306-40615-2")
    True
    >>> isbn10_valid("0306406153")
    False
    """
    core = _clean(text)
    if len(core) != 10 or not (core[:9].isascii() and core[:9].isdigit()):
        return False
    return isbn10_check_digit(core[:9]) == core[9].upper()


def isbn10_to_13(text):
    """Convert a valid ISBN-10 into the matching ISBN-13.

    The 13 digits are the prefix 978, the first nine digits of the ISBN-10
    (its own check character is dropped) and a new EAN-13 check digit. The
    result has no hyphens or spaces whatever the input had.

    Args:
        text: A valid ISBN-10, with or without hyphens and spaces.

    Returns:
        The ISBN-13 as a string of 13 digits.

    Raises:
        ValueError: If text is not a valid ISBN-10.

    >>> isbn10_to_13("0-306-40615-2")
    '9780306406157'
    >>> isbn10_to_13("080443039X")
    '9780804430395'
    """
    if not isbn10_valid(text):
        raise ValueError("not a valid ISBN-10")
    stem = "978" + _clean(text)[:9]
    return stem + str(ean13_check_digit(stem))


def ean13_check_digit(first12):
    """Return the EAN-13 check digit for the first twelve digits.

    The digits are weighted 1, 3, 1, 3 and so on from the left, so the first
    digit has weight 1 and the second has weight 3. The check digit is what
    must be added to the weighted sum to reach a multiple of 10, which is 0
    when the sum is already one.

    Args:
        first12: Exactly twelve digits, with no hyphens or spaces.

    Returns:
        The check digit as an int from 0 to 9.

    Raises:
        ValueError: If first12 is not exactly twelve digits.

    >>> ean13_check_digit("978030640615")
    7
    >>> ean13_check_digit("501234567890")
    0
    """
    if len(first12) != 12 or not (first12.isascii() and first12.isdigit()):
        raise ValueError("first12 must be exactly twelve digits")
    total = sum(int(ch) * (3 if i % 2 else 1) for i, ch in enumerate(first12))
    return (10 - total % 10) % 10
