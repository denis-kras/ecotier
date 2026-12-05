"""Permission sets stored as bit masks.

The five permissions and their bits are read 1, write 2, delete 4, share 8
and admin 16. A mask is an int that combines these bits.
"""

_BITS = (("read", 1), ("write", 2), ("delete", 4), ("share", 8), ("admin", 16))
_ALL = 31


def encode_perms(names):
    """Combine permission names into one mask.

    Each name adds its bit to the mask. Repeating a name has no extra effect,
    so ["read", "read"] is the same as ["read"]. An empty collection gives 0.

    Args:
        names: An iterable of permission names, lower case.

    Returns:
        The mask as an int from 0 to 31.

    Raises:
        ValueError: If a name is not one of the five permissions.

    >>> encode_perms(["read", "share"])
    9
    >>> encode_perms([])
    0
    """
    lookup = dict(_BITS)
    mask = 0
    for name in names:
        if name not in lookup:
            raise ValueError("unknown permission: %r" % (name,))
        mask |= lookup[name]
    return mask


def decode_perms(mask):
    """List the permission names that are set in a mask.

    The names come in ascending order of their bits: read, write, delete,
    share, admin. Bits above 16 are ignored.

    Args:
        mask: The mask, an int that is not negative.

    Returns:
        A list of permission names, possibly empty.

    >>> decode_perms(5)
    ['read', 'delete']
    >>> decode_perms(0)
    []
    """
    return [name for name, bit in _BITS if mask & bit]


def effective_mask(mask):
    """Expand a mask with the permissions that other permissions imply.

    Admin implies every permission. Delete implies write and write implies
    read, so delete also brings read. Share implies read. Bits above 16 are
    dropped from the result.

    Args:
        mask: The mask, an int that is not negative.

    Returns:
        The expanded mask as an int from 0 to 31.

    >>> effective_mask(4)
    7
    >>> effective_mask(16)
    31
    """
    mask &= _ALL
    if mask & 16:
        return _ALL
    if mask & 4:
        mask |= 2
    if mask & 2:
        mask |= 1
    if mask & 8:
        mask |= 1
    return mask


def has_all(mask, required):
    """Tell whether a mask grants every permission in a required mask.

    The comparison uses the effective mask, so implied permissions count: a
    mask holding delete satisfies a requirement of read. A required mask of
    0 is always satisfied.

    Args:
        mask: The granted mask, an int that is not negative.
        required: The needed mask, an int that is not negative.

    Returns:
        True when every needed permission is granted and False otherwise.

    >>> has_all(6, 3)
    True
    >>> has_all(1, 3)
    False
    """
    granted = effective_mask(mask)
    return granted & required == required
