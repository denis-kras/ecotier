"""Invoice numbers: building, reading, advancing and checking them.

A number looks like "INV-2026-00042": a prefix, a year and a sequence.
"""


def format_invoice_number(prefix, year, sequence, width=5):
    """Build an invoice number from its parts.

    The number is the prefix, the year and the sequence joined with hyphens.
    The sequence is padded with leading zeros to width digits, which defaults
    to 5. A sequence with more digits than width is not allowed.

    Args:
        prefix: Text such as "INV".
        year: The four digit year, an int.
        sequence: Running number within the year, an int of at least 1.
        width: Number of digits of the sequence. Defaults to 5.

    Returns:
        The invoice number as a string.

    Raises:
        ValueError: If sequence is below 1 or has more digits than width.

    >>> format_invoice_number("INV", 2026, 42)
    'INV-2026-00042'
    >>> format_invoice_number("INV", 2026, 7, 3)
    'INV-2026-007'
    """
    if sequence < 1:
        raise ValueError("sequence must be at least 1")
    digits = str(sequence)
    if len(digits) > width:
        raise ValueError("sequence does not fit in width")
    return f"{prefix}-{year}-{digits.zfill(width)}"


def parse_invoice_number(text):
    """Split an invoice number into its prefix, year and sequence.

    The last two hyphen separated parts are the year and the sequence, and
    everything before them is the prefix, so a prefix may contain hyphens
    itself. Leading zeros of the sequence are dropped.

    Args:
        text: An invoice number such as "INV-2026-00042".

    Returns:
        A tuple (prefix, year, sequence) of a string and two ints.

    Raises:
        ValueError: If the text does not have that shape.

    >>> parse_invoice_number("INV-2026-00042")
    ('INV', 2026, 42)
    >>> parse_invoice_number("EU-INV-2025-00007")
    ('EU-INV', 2025, 7)
    """
    parts = text.rsplit("-", 2)
    if len(parts) != 3 or not parts[0]:
        raise ValueError("not an invoice number: " + text)
    try:
        return parts[0], int(parts[1]), int(parts[2])
    except ValueError:
        raise ValueError("not an invoice number: " + text) from None


def next_invoice_number(last, year):
    """Return the invoice number that follows the last one issued.

    The prefix is kept. When last was issued in the given year the sequence
    goes up by 1, and in a new year the sequence starts again at 1. The new
    number is padded to 5 digits.

    Args:
        last: The last invoice number issued, such as "INV-2026-00042".
        year: The year of the new invoice, an int.

    Returns:
        The next invoice number as a string.

    >>> next_invoice_number("INV-2026-00042", 2026)
    'INV-2026-00043'
    >>> next_invoice_number("INV-2026-00042", 2027)
    'INV-2027-00001'
    """
    prefix, last_year, sequence = parse_invoice_number(last)
    if last_year == year:
        return format_invoice_number(prefix, year, sequence + 1)
    return format_invoice_number(prefix, year, 1)


def invoice_check_digit(text):
    """Return a check digit for an invoice number or any text with digits.

    Only the digits of the text count, and other characters are skipped. From
    the left the digits are weighted 3, 1, 3, 1 and so on and added up. The
    check digit is the amount that brings that sum up to the next multiple
    of 10, which is 0 when the sum already is one. Text with no digits gives 0.

    Args:
        text: The text to check.

    Returns:
        The check digit as an int from 0 to 9.

    >>> invoice_check_digit("12")
    5
    >>> invoice_check_digit("INV-2026-00042")
    2
    """
    total = 0
    weight = 3
    for char in text:
        if char.isdigit():
            total += int(char) * weight
            weight = 4 - weight
    return (10 - total % 10) % 10
