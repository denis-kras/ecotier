"""Work with inclusive date ranges written as (first_day, last_day) tuples.

Both ends of a range belong to the range, so a range whose two dates are the
same covers exactly one day. Dates are datetime.date values.
"""

from datetime import date, timedelta


def range_length_days(start, end):
    """Return how many calendar days a range covers.

    Both the first and the last day are counted, so a one-day range has a
    length of 1.

    Args:
        start: The first day of the range.
        end: The last day of the range, not earlier than start.

    Returns:
        The number of days as an int, at least 1.

    Raises:
        ValueError: If end is earlier than start.

    >>> range_length_days(date(2024, 3, 1), date(2024, 3, 31))
    31
    >>> range_length_days(date(2024, 3, 1), date(2024, 3, 1))
    1
    """
    if end < start:
        raise ValueError("end must not be earlier than start")
    return (end - start).days + 1


def overlap_days(first, second):
    """Return the number of days that two ranges have in common.

    Each range is a (start, end) tuple with both ends included. Ranges that
    only touch, such as one ending on the day before the other starts, share
    no days. Disjoint ranges give 0.

    Args:
        first: A (start, end) tuple of dates.
        second: A (start, end) tuple of dates.

    Returns:
        The number of shared days as an int, 0 or more.

    >>> overlap_days((date(2024, 1, 1), date(2024, 1, 10)), (date(2024, 1, 8), date(2024, 1, 20)))
    3
    >>> overlap_days((date(2024, 1, 1), date(2024, 1, 5)), (date(2024, 1, 6), date(2024, 1, 9)))
    0
    """
    low = max(first[0], second[0])
    high = min(first[1], second[1])
    return max(0, (high - low).days + 1)


def merge_ranges(ranges):
    """Combine ranges that overlap or that touch into the fewest ranges.

    Two ranges are merged when they share at least one day, and also when
    one ends on the day immediately before the other starts (adjacent
    ranges). The input order does not matter and the input is not modified.

    Args:
        ranges: A list of (start, end) tuples of dates, possibly empty.

    Returns:
        A new list of (start, end) tuples, sorted by start, in which no two
        ranges overlap or touch.

    >>> merge_ranges([(date(2024, 1, 3), date(2024, 1, 8)), (date(2024, 1, 1), date(2024, 1, 4))])
    [(datetime.date(2024, 1, 1), datetime.date(2024, 1, 8))]
    >>> merge_ranges([])
    []
    """
    merged = []
    for start, end in sorted(ranges):
        if merged and start <= merged[-1][1] + timedelta(days=1):
            if end > merged[-1][1]:
                merged[-1] = (merged[-1][0], end)
        else:
            merged.append((start, end))
    return merged


def split_into_chunks(start, end, chunk_days):
    """Cut a range into consecutive ranges of a fixed length.

    The chunks follow each other without gaps or overlaps, starting at
    start. Every chunk covers chunk_days days except possibly the last, which
    is shorter when the range length is not a multiple of chunk_days.

    Args:
        start: The first day of the range.
        end: The last day of the range (included).
        chunk_days: The length of each chunk in days, a positive int.

    Returns:
        A list of (start, end) tuples. It is empty when end is earlier than
        start.

    Raises:
        ValueError: If chunk_days is less than 1.

    >>> split_into_chunks(date(2024, 1, 1), date(2024, 1, 3), 2)
    [(datetime.date(2024, 1, 1), datetime.date(2024, 1, 2)), (datetime.date(2024, 1, 3), datetime.date(2024, 1, 3))]
    """
    if chunk_days < 1:
        raise ValueError("chunk_days must be at least 1")
    chunks = []
    current = start
    while current <= end:
        last = min(current + timedelta(days=chunk_days - 1), end)
        chunks.append((current, last))
        current = last + timedelta(days=1)
    return chunks
