"""Scope and boundary facts about IPv4 addresses such as "172.16.5.9"."""


def _octets(text):
    parts = text.strip().split(".")
    if len(parts) != 4 or not all(p.isascii() and p.isdigit() and int(p) < 256 for p in parts):
        raise ValueError("bad address: %r" % text)
    return [int(p) for p in parts]


def address_class(text):
    """Return the classful letter of an address, from its first octet.

    First octets 0 to 127 are class "A", 128 to 191 are "B", 192 to 223 are
    "C", 224 to 239 are "D" (multicast) and 240 to 255 are "E" (reserved).
    Both ends of each range belong to that class.

    Args:
        text: Address text such as "10.0.0.1".

    Returns:
        One of "A", "B", "C", "D" and "E".

    Raises:
        ValueError: If the text is not a valid dotted address.

    >>> address_class("10.0.0.1")
    'A'
    >>> address_class("192.168.1.1")
    'C'
    """
    first = _octets(text)[0]
    if first <= 127:
        return "A"
    if first <= 191:
        return "B"
    if first <= 223:
        return "C"
    if first <= 239:
        return "D"
    return "E"


def is_rfc1918(text):
    """Tell whether an address is in the private ranges of RFC 1918.

    The private ranges are 10.0.0.0 to 10.255.255.255, 172.16.0.0 to
    172.31.255.255 and 192.168.0.0 to 192.168.255.255. All three ranges are
    inclusive at both ends, so 172.31.255.255 is private and 172.32.0.0 is
    not.

    Args:
        text: Address text such as "192.168.0.10".

    Returns:
        True if the address is private, False otherwise.

    Raises:
        ValueError: If the text is not a valid dotted address.

    >>> is_rfc1918("10.1.2.3")
    True
    >>> is_rfc1918("8.8.8.8")
    False
    """
    first, second = _octets(text)[:2]
    if first == 10:
        return True
    if first == 172:
        return 16 <= second <= 31
    return first == 192 and second == 168


def wildcard_mask(prefix):
    """Return the wildcard (inverse netmask) text for a prefix length.

    The wildcard has zero bits where the netmask has one bits and the other
    way round, so a prefix of 24 gives "0.0.0.255". A prefix of 0 gives
    "255.255.255.255" and a prefix of 32 gives "0.0.0.0".

    Args:
        prefix: The prefix length, an int from 0 to 32.

    Returns:
        The wildcard mask as dotted text.

    Raises:
        ValueError: If prefix is outside 0 to 32.

    >>> wildcard_mask(24)
    '0.0.0.255'
    >>> wildcard_mask(22)
    '0.0.3.255'
    """
    if not 0 <= prefix <= 32:
        raise ValueError("prefix must be 0 to 32")
    inverse = (1 << (32 - prefix)) - 1
    return ".".join(str(b) for b in inverse.to_bytes(4, "big"))


def broadcast_address(text, prefix):
    """Return the last address of the block that contains an address.

    The block is the one of the given prefix length. All host bits of the
    address are set to one, and the network bits are kept.

    Args:
        text: Address text, which need not be the network address.
        prefix: The prefix length, an int from 0 to 32.

    Returns:
        The broadcast address as dotted text.

    Raises:
        ValueError: If the address is invalid or prefix is outside 0 to 32.

    >>> broadcast_address("192.168.1.77", 24)
    '192.168.1.255'
    >>> broadcast_address("10.1.2.3", 8)
    '10.255.255.255'
    """
    if not 0 <= prefix <= 32:
        raise ValueError("prefix must be 0 to 32")
    number = int.from_bytes(bytes(_octets(text)), "big")
    number |= (1 << (32 - prefix)) - 1
    return ".".join(str(b) for b in number.to_bytes(4, "big"))
