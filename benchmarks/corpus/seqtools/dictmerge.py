"""Combining, comparing and reshaping plain dictionaries.

The functions build new dictionaries and leave their arguments untouched.
Keys are assumed to be hashable and values may be anything.
"""


def deep_merge(base, override):
    """Merge two dictionaries, descending into values that are dictionaries.

    The result starts with the keys of base in their order, followed by the
    keys that only override has. When a key is in both and both values are
    dictionaries, those are merged the same way. In every other case the value
    from override wins, even when it is None. Neither argument is modified.

    Args:
        base: The dictionary with the default values.
        override: The dictionary whose values take precedence.

    Returns:
        A new dictionary.

    >>> deep_merge({"a": 1, "b": {"x": 1, "y": 2}}, {"b": {"y": 3}, "c": 4})
    {'a': 1, 'b': {'x': 1, 'y': 3}, 'c': 4}
    >>> deep_merge({"a": {"x": 1}}, {"a": 5})
    {'a': 5}
    """
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def diff_dicts(old, new):
    """Describe how a dictionary changed from an old to a new version.

    The result has three entries. "added" maps each key that only new has to
    its value. "removed" maps each key that only old has to its old value.
    "changed" maps each key in both whose values are not equal to a tuple of
    (old value, new value). Keys with equal values are left out everywhere.

    Args:
        old: The earlier dictionary.
        new: The later dictionary.

    Returns:
        A dictionary with the keys "added", "removed" and "changed".

    >>> diff_dicts({"a": 1, "b": 2}, {"b": 3, "c": 4})
    {'added': {'c': 4}, 'removed': {'a': 1}, 'changed': {'b': (2, 3)}}
    >>> diff_dicts({"a": 1}, {"a": 1})
    {'added': {}, 'removed': {}, 'changed': {}}
    """
    added = {k: v for k, v in new.items() if k not in old}
    removed = {k: v for k, v in old.items() if k not in new}
    changed = {k: (old[k], new[k]) for k in old if k in new and old[k] != new[k]}
    return {"added": added, "removed": removed, "changed": changed}


def pick_keys(mapping, keys):
    """Copy only the wanted keys out of a dictionary.

    The result follows the order of keys, not the order of mapping. A wanted
    key that mapping does not have is skipped without an error, and a key
    that is listed twice appears once.

    Args:
        mapping: The source dictionary.
        keys: An iterable of the keys to keep.

    Returns:
        A new dictionary with at most one entry per listed key.

    >>> pick_keys({"a": 1, "b": 2, "c": 3}, ["c", "a"])
    {'c': 3, 'a': 1}
    >>> pick_keys({"a": 1}, ["z"])
    {}
    """
    picked = {}
    for key in keys:
        if key in mapping:
            picked[key] = mapping[key]
    return picked


def invert_dict(mapping):
    """Swap the keys and the values of a dictionary.

    Every value becomes a key that maps to the key it came from. When several
    keys share the same value, the first of them in the iteration order of
    mapping is kept and the later ones are dropped. The values must be
    hashable.

    Args:
        mapping: A dictionary whose values are hashable.

    Returns:
        A new dictionary, ordered by the first appearance of each value.

    >>> invert_dict({"a": 1, "b": 2})
    {1: 'a', 2: 'b'}
    >>> invert_dict({})
    {}
    """
    inverted = {}
    for key, value in mapping.items():
        if value not in inverted:
            inverted[value] = key
    return inverted
