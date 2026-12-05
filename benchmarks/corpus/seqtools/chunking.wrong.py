"""Splitting a list into chunks, parts and windows.

All functions return new lists and never change their input.
"""


def chunk_list(items, size):
    """Cut a list into consecutive chunks of at most the given size.

    Every chunk has exactly size items except the last one, which holds the
    remainder and is never empty. An empty list gives an empty list of chunks.

    Args:
        items: A list, possibly empty.
        size: Items per chunk, an int of at least 1.

    Returns:
        A list of lists, in input order.

    Raises:
        ValueError: If size is smaller than 1.

    >>> chunk_list([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    return [list(items[i:i + size]) for i in range(0, len(items), size)]


def sliding_windows(items, size, step=1):
    """Return the windows of a list that start every step items.

    The first window starts at index 0 and each next window starts step items
    later. Only complete windows of exactly size items are returned, so a
    list shorter than size gives an empty list.

    Args:
        items: A list, possibly empty.
        size: Items per window, an int of at least 1.
        step: Distance between window starts, an int of at least 1. Defaults
            to 1.

    Returns:
        A list of lists.

    Raises:
        ValueError: If size or step is smaller than 1.

    >>> sliding_windows([1, 2, 3, 4], 2)
    [[1, 2], [2, 3], [3, 4]]
    """
    if size < 1 or step < 1:
        raise ValueError("size and step must be at least 1")
    last_start = len(items) - size
    return [list(items[i:i + size]) for i in range(0, last_start + 1, step)]


def split_even(items, parts):
    """Divide a list into an exact number of parts of nearly equal length.

    The result always has exactly parts lists. Their lengths differ by at most
    one, and the longer parts come first: when the items do not divide evenly,
    the first len(items) % parts parts get one extra item. When there are
    fewer items than parts, the last parts are empty.

    Args:
        items: A list, possibly empty.
        parts: The number of parts, an int of at least 1.

    Returns:
        A list of parts lists that joins back into the input order.

    Raises:
        ValueError: If parts is smaller than 1.

    >>> split_even([1, 2, 3, 4, 5, 6], 3)
    [[1, 2], [3, 4], [5, 6]]
    >>> split_even([1, 2, 3], 1)
    [[1, 2, 3]]
    """
    if parts < 1:
        raise ValueError("parts must be at least 1")
    base, extra = divmod(len(items), parts)
    result = []
    start = 0
    for index in range(parts):
        end = start + base + (1 if index >= parts - extra else 0)
        result.append(list(items[start:end]))
        start = end
    return result


def chunk_by_total(items, limit):
    """Group numbers in order so that each group sums to at most the limit.

    The limit is inclusive: a group whose sum equals the limit is allowed. A
    number is added to the current group while the sum stays within the limit,
    otherwise it starts a new group. A single number larger than the limit
    sits alone in its own group.

    Args:
        items: A list of numbers that are not negative, possibly empty.
        limit: The largest allowed group sum, a number above 0.

    Returns:
        A list of lists in input order.

    Raises:
        ValueError: If limit is not above 0.

    >>> chunk_by_total([4, 3, 5, 2, 6], 8)
    [[4, 3], [5, 2], [6]]
    """
    if limit <= 0:
        raise ValueError("limit must be above 0")
    groups = []
    current = []
    total = 0
    for value in items:
        if current and total + value > limit:
            groups.append(current)
            current = []
            total = 0
        current.append(value)
        total += value
    if current:
        groups.append(current)
    return groups
