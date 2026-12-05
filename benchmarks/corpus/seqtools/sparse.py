"""Working with sparse sets of whole numbers written as ranges.

Ranges are inclusive at both ends and the numbers are ints. The text form is
the one used in page selections, such as "1-3,5,7-9".
"""


def compress_ranges(numbers):
    """Write a collection of ints as comma separated ranges.

    The numbers are sorted and duplicates are ignored. Each run of two or more
    consecutive numbers is written as "first-last", and a number on its own is
    written plainly, so {1, 2, 3, 5} becomes "1-3,5". An empty collection
    gives an empty string.

    Args:
        numbers: An iterable of ints that are not negative.

    Returns:
        The text, with no spaces.

    >>> compress_ranges([5, 1, 2, 3, 7, 8])
    '1-3,5,7-8'
    """
    ordered = sorted(set(numbers))
    parts = []
    index = 0
    while index < len(ordered):
        end = index
        while end + 1 < len(ordered) and ordered[end + 1] == ordered[end] + 1:
            end += 1
        if end > index:
            parts.append(f"{ordered[index]}-{ordered[end]}")
        else:
            parts.append(str(ordered[index]))
        index = end + 1
    return ",".join(parts)


def expand_ranges(text):
    """Read comma separated numbers and ranges into a list of ints.

    Each part is either a number or "first-last" with both ends included.
    Spaces around parts are ignored and empty parts are skipped. The ints are
    listed in the order written, and numbers that appear twice are listed
    twice.

    Args:
        text: A string such as "1-3, 5".

    Returns:
        A list of ints.

    Raises:
        ValueError: If a range has its first number above its last, or a part
            is not a number.

    >>> expand_ranges("1-3, 5")
    [1, 2, 3, 5]
    """
    numbers = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            first_text, last_text = part.split("-", 1)
            first, last = int(first_text), int(last_text)
            if first > last:
                raise ValueError(f"range {part!r} runs backwards")
            numbers.extend(range(first, last + 1))
        else:
            numbers.append(int(part))
    return numbers


def missing_numbers(numbers, low, high):
    """Find the whole numbers in a span that a collection does not contain.

    The span runs from low to high and both ends are included, so a missing
    low or a missing high is reported. Numbers outside the span are ignored.
    The result is ascending. When low is above high the span is empty.

    Args:
        numbers: An iterable of ints.
        low: The first number of the span.
        high: The last number of the span.

    Returns:
        A list of ints.

    >>> missing_numbers([1, 2, 4, 5], 1, 5)
    [3]
    """
    present = set(numbers)
    return [n for n in range(low, high + 1) if n not in present]


def merge_intervals(intervals):
    """Combine whole-number intervals that overlap or touch.

    An interval is a (start, end) pair with both ends included. Two intervals
    are merged when they share a number or when one ends exactly one below
    where the next one starts, so (1, 3) and (4, 6) become (1, 6). The result
    is sorted by start.

    Args:
        intervals: A list of (start, end) int pairs, possibly empty.

    Returns:
        A list of (start, end) tuples that neither overlap nor touch.

    Raises:
        ValueError: If an interval has start above end.

    >>> merge_intervals([(5, 6), (1, 3), (2, 4)])
    [(1, 6)]
    """
    for start, end in intervals:
        if start > end:
            raise ValueError("start must not be above end")
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged
