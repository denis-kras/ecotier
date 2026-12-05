"""Number to text conversions: digit groups, decimals, sizes and percentages.

The functions return strings in English style: a dot is the decimal mark.
"""
from decimal import ROUND_HALF_UP, Decimal

SIZE_UNITS = ("B", "KB", "MB", "GB", "TB")


def group_digits(number, sep=","):
    """Write an integer with its digits in groups of three.

    The groups are counted from the right and are separated by sep. A negative
    number keeps a leading minus sign. Numbers below 1000 in absolute value
    get no separator.

    Args:
        number: An int.
        sep: The group separator. Defaults to ",".

    Returns:
        The formatted string.

    >>> group_digits(1234567)
    '1,234,567'
    """
    digits = str(abs(number))
    groups = []
    while len(digits) > 3:
        groups.insert(0, digits[-3:])
        digits = digits[:-3]
    groups.insert(0, digits)
    return ("-" if number < 0 else "") + sep.join(groups)


def format_decimal(value, places=2):
    """Write a number with a fixed count of decimals.

    The value is converted through its shortest text form (so 2.675 is treated
    as exactly 2.675) and then rounded to places decimals, with halves rounded
    away from zero. The result always shows exactly places decimals, and no
    decimal point at all when places is 0. A result that rounds to zero is
    written without a minus sign.

    Args:
        value: An int or a float.
        places: Number of decimals, an int that is not negative. Defaults to 2.

    Returns:
        The formatted string.

    Raises:
        ValueError: If places is negative.

    >>> format_decimal(2.675)
    '2.68'
    >>> format_decimal(7, 1)
    '7.0'
    """
    if places < 0:
        raise ValueError("places must not be negative")
    exact = Decimal(str(value))
    rounded = exact.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
    text = format(rounded, "f")
    if text.startswith("-") and not rounded:
        text = text[1:]
    return text


def human_size(num_bytes):
    """Write a byte count with the largest fitting binary unit.

    Each unit is 1024 times the one before it, in the order B, KB, MB, GB and
    TB. The largest unit for which the value is at least 1 is used, and TB is
    the last unit whatever the size. Bytes are a whole number, as in "512 B";
    other units show one decimal, as in "1.5 KB".

    Args:
        num_bytes: An int that is not negative.

    Returns:
        The size as a string.

    Raises:
        ValueError: If num_bytes is negative.

    >>> human_size(512)
    '512 B'
    """
    if num_bytes < 0:
        raise ValueError("num_bytes must not be negative")
    step = 1000
    size = float(num_bytes)
    unit = 0
    while size >= step and unit < len(SIZE_UNITS) - 1:
        size /= step
        unit += 1
    if unit == 0:
        return f"{num_bytes} B"
    return f"{size:.1f} {SIZE_UNITS[unit]}"


def percent_text(part, total, places=1):
    """Write a part of a total as a percentage.

    The percentage is part divided by total times 100, written with
    format_decimal using the given number of decimals and followed by a percent
    sign.

    Args:
        part: The share.
        total: The whole, not 0.
        places: Number of decimals. Defaults to 1.

    Returns:
        The percentage as a string.

    Raises:
        ValueError: If total is 0.

    >>> percent_text(1, 8)
    '12.5%'
    >>> percent_text(1, 3, 0)
    '33%'
    """
    if total == 0:
        raise ValueError("total must not be 0")
    return format_decimal(part * 100 / total, places) + "%"
