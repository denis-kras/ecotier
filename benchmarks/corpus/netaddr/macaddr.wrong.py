"""MAC address text handling for 48-bit hardware addresses.

Addresses are strings of twelve hex digits, written with or without
separators. The canonical text form is six lowercase pairs joined by colons.
"""

_HEX = "0123456789abcdef"


def normalize_mac(text):
    """Rewrite a MAC address in canonical lowercase colon form.

    Surrounding whitespace is ignored. The separators ":", "-" and "." are
    removed wherever they appear, so "aa-bb-cc-dd-ee-ff", "aabb.ccdd.eeff" and
    "aabbccddeeff" are all accepted. Exactly twelve hex digits must remain.

    Args:
        text: MAC address text in any of the accepted notations.

    Returns:
        The address as six lowercase hex pairs joined by colons.

    Raises:
        ValueError: If the remaining characters are not exactly twelve hex
            digits.

    >>> normalize_mac("0A1B.2C3D.4E5F")
    '0a:1b:2c:3d:4e:5f'
    >>> normalize_mac(" 00-11-22-33-44-55 ")
    '00:11:22:33:44:55'
    """
    digits = text.strip().lower()
    for separator in ":-.":
        digits = digits.replace(separator, "")
    if len(digits) != 12 or any(ch not in _HEX for ch in digits):
        raise ValueError("not a MAC address: %r" % text)
    return ":".join(digits[i:i + 2] for i in range(0, 12, 2))


def mac_to_int(text):
    """Convert a MAC address to its 48-bit integer value.

    The first pair is the most significant byte. The text may use any
    notation that normalize_mac accepts.

    Args:
        text: MAC address text.

    Returns:
        The address as an int from 0 to 281474976710655.

    Raises:
        ValueError: If the text is not a MAC address.

    >>> mac_to_int("00:00:00:00:01:00")
    256
    >>> mac_to_int("ff-ff-ff-ff-ff-ff")
    281474976710655
    """
    return int(normalize_mac(text).replace(":", ""), 16)


def mac_flags(text):
    """Report the two flag bits in the first octet of a MAC address.

    The multicast (group) flag is the least significant bit of the first
    octet. The locally administered flag is the next bit, the one worth 2.
    The two flags are independent of each other.

    Args:
        text: MAC address text.

    Returns:
        A tuple (multicast, local) of two bools.

    Raises:
        ValueError: If the text is not a MAC address.

    >>> mac_flags("01:00:5e:00:00:fb")
    (True, False)
    >>> mac_flags("02-00-00-00-00-01")
    (False, True)
    """
    first = mac_to_int(text) >> 40
    return bool(first & 1), bool(first & 2)


def mac_increment(text, step=1):
    """Add a step to a MAC address and return the canonical text.

    The step defaults to 1 and may be negative. The arithmetic is modulo
    2 to the power 48: stepping past ff:ff:ff:ff:ff:ff wraps around to
    00:00:00:00:00:00, and stepping below zero wraps to the top of the range.

    Args:
        text: MAC address text.
        step: The signed amount to add, an int. Defaults to 1.

    Returns:
        The new address in canonical lowercase colon form.

    Raises:
        ValueError: If the text is not a MAC address.

    >>> mac_increment("00:00:00:00:00:ff")
    '00:00:00:00:01:00'
    >>> mac_increment("00:00:00:00:00:01", -1)
    '00:00:00:00:00:00'
    """
    value = min(max(mac_to_int(text) + step, 0), (1 << 48) - 1)
    digits = "%012x" % value
    return ":".join(digits[i:i + 2] for i in range(0, 12, 2))
