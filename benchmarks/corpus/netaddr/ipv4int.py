"""Conversion between dotted IPv4 text, 32-bit integers and prefix lengths.

Addresses are plain strings such as "192.168.0.1" or plain ints from 0 to
4294967295. Masks are ints with the leading bits set. Nothing here touches a
network, and every function is pure.
"""


def dotted_to_int(text):
    """Convert dotted-quad text to its 32-bit integer value.

    The first octet is the most significant byte. Exactly four decimal octets
    from 0 to 255 are required, and whitespace around the whole text is
    ignored. Leading zeros inside an octet are accepted, so "010" is 10.

    Args:
        text: Address text such as "10.0.0.1".

    Returns:
        The address as an int from 0 to 4294967295.

    Raises:
        ValueError: If there are not exactly four octets, an octet is not made
            of decimal digits, or an octet is above 255.

    >>> dotted_to_int("10.0.0.1")
    167772161
    >>> dotted_to_int(" 0.0.1.0 ")
    256
    """
    parts = text.strip().split(".")
    if len(parts) != 4:
        raise ValueError("expected four octets")
    value = 0
    for part in parts:
        if not (part.isascii() and part.isdigit()) or int(part) > 255:
            raise ValueError("bad octet: %r" % part)
        value = value * 256 + int(part)
    return value


def int_to_dotted(value):
    """Convert a 32-bit integer to dotted-quad text.

    The most significant byte is written first and the octets carry no
    leading zeros. Both ends of the range are valid: 0 gives "0.0.0.0" and
    4294967295 gives "255.255.255.255". Values outside that range are not
    wrapped around; they are rejected.

    Args:
        value: The address as an int.

    Returns:
        The address text.

    Raises:
        ValueError: If value is negative or larger than 4294967295.

    >>> int_to_dotted(3232235521)
    '192.168.0.1'
    >>> int_to_dotted(0)
    '0.0.0.0'
    """
    if not 0 <= value <= 0xFFFFFFFF:
        raise ValueError("value out of range")
    return ".".join(str((value >> shift) & 255) for shift in (24, 16, 8, 0))


def prefix_to_mask(prefix):
    """Return the netmask for a prefix length as an int.

    The mask has its top prefix bits set to one and all remaining bits set to
    zero. A prefix of 0 gives 0 and a prefix of 32 gives 4294967295.

    Args:
        prefix: Number of leading one bits, an int from 0 to 32.

    Returns:
        The mask as an int from 0 to 4294967295.

    Raises:
        ValueError: If prefix is outside 0 to 32.

    >>> prefix_to_mask(24)
    4294967040
    >>> prefix_to_mask(0)
    0
    """
    if not 0 <= prefix <= 32:
        raise ValueError("prefix must be 0 to 32")
    return (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF


def mask_to_prefix(mask_text):
    """Return the prefix length of a dotted netmask.

    The prefix length is the number of one bits. The mask must be contiguous:
    all ones first and then all zeros, so "255.255.0.0" is valid and
    "255.0.255.0" is not and raises an error.

    Args:
        mask_text: Netmask text such as "255.255.255.0".

    Returns:
        The prefix length as an int from 0 to 32.

    Raises:
        ValueError: If the text is not a valid address, or the mask is not
            contiguous.

    >>> mask_to_prefix("255.255.255.0")
    24
    >>> mask_to_prefix("255.255.255.252")
    30
    """
    value = dotted_to_int(mask_text)
    ones = bin(value).count("1")
    if value != prefix_to_mask(ones):
        raise ValueError("mask is not contiguous")
    return ones
