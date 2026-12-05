"""Flattening and rebuilding nested lists and nested dictionaries.

Lists and tuples are containers, strings are not. Arguments are not modified.
"""


def flatten_list(nested, depth=None):
    """Flatten nested lists and tuples into one list, left to right.

    With depth None every level is flattened. With an int depth only that many
    levels of nesting are opened: depth 1 opens the items of nested itself,
    and depth 0 opens nothing and returns a shallow copy. Strings and other
    values are kept as single items.

    Args:
        nested: A list or tuple that may contain more lists and tuples.
        depth: The number of levels to open, an int of 0 or more, or None for
            all levels.

    Returns:
        A new flat list.

    Raises:
        ValueError: If depth is negative.

    >>> flatten_list([1, [2, [3, 4]], "ab"])
    [1, 2, 3, 4, 'ab']
    >>> flatten_list([1, [2, [3]]], depth=1)
    [1, 2, [3]]
    """
    if depth is not None and depth < 0:
        raise ValueError("depth must not be negative")
    flat = []
    for item in nested:
        if isinstance(item, (list, tuple)) and (depth is None or depth > 0):
            inner = None if depth is None else depth - 1
            flat.extend(flatten_list(item, inner))
        else:
            flat.append(item)
    return flat


def flatten_dict(mapping, sep="."):
    """Turn nested dictionaries into one dictionary with joined keys.

    The key of a nested value is the chain of keys from the outside in, each
    converted with str and joined with sep. A value that is an empty
    dictionary is kept as a leaf under its joined key, with {} as its value.
    The order follows a depth-first walk of mapping.

    Args:
        mapping: A dictionary whose values may be dictionaries.
        sep: The text placed between joined keys. Defaults to ".".

    Returns:
        A dictionary without dictionary values other than empty ones.

    >>> flatten_dict({"a": {"b": 1, "c": {"d": 2}}, "e": 3})
    {'a.b': 1, 'a.c.d': 2, 'e': 3}
    """
    flat = {}
    for key, value in mapping.items():
        name = str(key)
        if isinstance(value, dict) and value:
            for sub_name, leaf in flatten_dict(value, sep).items():
                flat[name + sep + sub_name] = leaf
        else:
            flat[name] = value
    return flat


def unflatten_dict(flat, sep="."):
    """Rebuild nested dictionaries from keys that are joined with a separator.

    Each key is split at every occurrence of sep and the pieces become the
    chain of nested keys. All resulting keys are strings. The input is assumed
    to be consistent, so no key may be both a leaf and the start of a longer
    key.

    Args:
        flat: A dictionary with string keys.
        sep: The text that separates the pieces. Defaults to ".".

    Returns:
        A new nested dictionary.

    Raises:
        ValueError: If sep is an empty string.

    >>> unflatten_dict({"a.b": 1, "a.c": 2, "d": 3})
    {'a': {'b': 1, 'c': 2}, 'd': 3}
    """
    if not sep:
        raise ValueError("sep must not be empty")
    result = {}
    for name, value in flat.items():
        pieces = name.split(sep)
        node = result
        for piece in pieces[:-1]:
            node = node.setdefault(piece, {})
        node[pieces[-1]] = value
    return result


def count_leaves(nested):
    """Count the values in a nested structure of lists and tuples.

    Every item that is not a list or a tuple counts as one leaf, including
    strings and None. Containers themselves are not counted, so an empty list
    adds 0, at any depth.

    Args:
        nested: A list or tuple that may contain more lists and tuples.

    Returns:
        The number of leaves as an int.

    >>> count_leaves([1, [2, [3, 4]], "ab"])
    5
    >>> count_leaves([[], [[]]])
    0
    """
    total = 0
    for item in nested:
        if isinstance(item, (list, tuple)):
            total += count_leaves(item)
        else:
            total += 1
    return total
