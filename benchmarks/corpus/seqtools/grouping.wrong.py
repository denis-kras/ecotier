"""Grouping, partitioning and bucketing of list items.

Order inside every group follows the order of the input. The functions
return new containers and never modify their arguments.
"""


def group_by_key(items, key):
    """Collect items into lists that share the same key value.

    The result maps each key value to the list of its items in input order.
    The keys of the result appear in the order in which each key value was
    first seen. The key values must be hashable.

    Args:
        items: A list, possibly empty.
        key: A function from an item to its group key.

    Returns:
        A dictionary from key value to a non-empty list of items.

    >>> group_by_key(["apple", "avocado", "banana"], lambda s: s[0])
    {'a': ['apple', 'avocado'], 'b': ['banana']}
    >>> group_by_key([], len)
    {}
    """
    groups = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    return groups


def partition_by(items, predicate):
    """Split a list into the items that pass a test and those that do not.

    An item passes when predicate returns a true value for it. Both lists keep
    the input order, and every item lands in exactly one of them.

    Args:
        items: A list, possibly empty.
        predicate: A function from an item to a truthy or falsy value.

    Returns:
        A tuple (passing, failing) of two lists.

    >>> partition_by([1, 2, 3, 4, 5], lambda n: n % 2 == 0)
    ([2, 4], [1, 3, 5])
    >>> partition_by([], bool)
    ([], [])
    """
    passing = []
    failing = []
    for item in items:
        (passing if predicate(item) else failing).append(item)
    return passing, failing


def split_at_markers(items, marker):
    """Cut a list into groups at every item equal to a marker value.

    The marker items themselves are dropped. Neighbouring markers, or a
    marker at the start or the end, produce empty groups, so the result always
    has one more group than the list has markers. An empty list gives one
    empty group.

    Args:
        items: A list, possibly empty.
        marker: The value that separates the groups.

    Returns:
        A list of lists, never empty.

    >>> split_at_markers([1, 0, 2, 3, 0], 0)
    [[1], [2, 3], []]
    >>> split_at_markers([], 0)
    [[]]
    """
    groups = [[]]
    for item in items:
        if item == marker:
            groups.append([])
        else:
            groups[-1].append(item)
    return groups


def bucket_numbers(values, width):
    """Sort numbers into buckets of equal width.

    A bucket is named by its lower end, which is the largest multiple of width
    that is not above the value, so the lower end is inclusive and the upper
    end exclusive. Rounding is toward minus infinity, which means that -1 with
    width 5 falls into bucket -5. The buckets are returned in ascending order.

    Args:
        values: A list of numbers, possibly empty.
        width: The bucket width, a number above 0.

    Returns:
        A dictionary from bucket start to the list of its values in input
        order.

    Raises:
        ValueError: If width is not above 0.

    >>> bucket_numbers([1, 7, 12, 3], 5)
    {0: [1, 3], 5: [7], 10: [12]}
    >>> bucket_numbers([], 5)
    {}
    """
    if width <= 0:
        raise ValueError("width must be above 0")
    buckets = {}
    for value in values:
        start = int(value / width) * width
        buckets.setdefault(start, []).append(value)
    return {start: buckets[start] for start in sorted(buckets)}
