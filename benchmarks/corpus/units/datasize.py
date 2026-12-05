"""Data sizes: parsing, display, ordering and transfer times.

Sizes are whole numbers of bytes. Decimal prefixes (KB, MB, GB) are powers of
1000 and binary prefixes (KiB, MiB, GiB) are powers of 1024.
"""
import math

_UNITS = {"B": 1, "KB": 1000, "MB": 1000 ** 2, "GB": 1000 ** 3,
          "KiB": 1024, "MiB": 1024 ** 2, "GiB": 1024 ** 3}


def parse_size(text):
    """Parse text such as "1.5 KiB" into a whole number of bytes.

    The text is a number, white space, and one unit out of B, KB, MB, GB, KiB,
    MiB and GiB. Unit matching is case-insensitive, so "kib" and "KIB" are
    the same as "KiB". The byte count is the number times the unit factor,
    with halves rounded up.

    Args:
        text: The size text, for example "2 MB".

    Returns:
        The size in bytes as an int.

    Raises:
        ValueError: If the text is not a number followed by a known unit, or
            the number is negative.

    >>> parse_size("1.5 KiB")
    1536
    >>> parse_size("2 MB")
    2000000
    """
    parts = text.split()
    if len(parts) != 2:
        raise ValueError("expected a number and a unit")
    number = float(parts[0])
    if number < 0:
        raise ValueError("size must not be negative")
    for name, factor in _UNITS.items():
        if name.lower() == parts[1].lower():
            return int(number * factor + 0.5)
    raise ValueError("unknown unit")


def humanize_bytes(size):
    """Format a byte count with the largest binary unit that keeps it above 1.

    Below 1024 bytes the text is the whole number and " B". From 1024 bytes
    on, the size is divided by 1024 until it is below 1024 or the unit is GiB,
    and shown with exactly one decimal, for example "1.5 KiB".

    Args:
        size: Number of bytes, an int that is not negative.

    Returns:
        The formatted text.

    Raises:
        ValueError: If size is negative.

    >>> humanize_bytes(1536)
    '1.5 KiB'
    >>> humanize_bytes(500)
    '500 B'
    """
    if size < 0:
        raise ValueError("size must not be negative")
    if size < 1024:
        return f"{size} B"
    value = float(size)
    for unit in ("KiB", "MiB", "GiB"):
        value /= 1024
        if value < 1024 or unit == "GiB":
            return f"{value:.1f} {unit}"


def transfer_seconds(size_bytes, megabits_per_second):
    """Return how long a transfer takes, in whole seconds.

    One megabit is 1,000,000 bits and a byte has 8 bits. The time is the size
    in bits divided by the line speed in bits per second, rounded up to the
    next whole second. An empty transfer takes 0 seconds.

    Args:
        size_bytes: Amount to move in bytes, not negative.
        megabits_per_second: Line speed in megabits per second, positive.

    Returns:
        The duration in seconds as an int.

    Raises:
        ValueError: If size_bytes is negative or the speed is not positive.

    >>> transfer_seconds(125000000, 1000)
    1
    >>> transfer_seconds(0, 50)
    0
    """
    if size_bytes < 0:
        raise ValueError("size must not be negative")
    if megabits_per_second <= 0:
        raise ValueError("speed must be positive")
    return math.ceil(size_bytes * 8 / (megabits_per_second * 1000000))


def sort_sizes(texts):
    """Sort size texts from the smallest to the largest.

    Each text is read with parse_size. Sizes that are equal in bytes keep the
    order they had in the input. The input list is not changed.

    Args:
        texts: A list of size texts, possibly empty.

    Returns:
        A new list with the same texts in ascending order of size.

    Raises:
        ValueError: If a text cannot be parsed.

    >>> sort_sizes(["1 KB", "10 B"])
    ['10 B', '1 KB']
    >>> sort_sizes([])
    []
    """
    return sorted(texts, key=parse_size)
