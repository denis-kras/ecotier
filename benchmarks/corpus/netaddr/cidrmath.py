"""CIDR block arithmetic on text such as "192.168.4.0/22" (prefix 0 to 32)."""


def _to_int(text):
    parts = text.split(".")
    if len(parts) != 4 or not all(p.isascii() and p.isdigit() and int(p) < 256 for p in parts):
        raise ValueError("bad address: %r" % text)
    return int.from_bytes(bytes(int(p) for p in parts), "big")


def parse_cidr(text):
    """Split CIDR text into a network integer and a prefix length.

    The text is a dotted address, a slash and a prefix length from 0 to 32.
    Host bits in the address are cleared, so "10.1.2.3/8" gives the network
    10.0.0.0. The slash and the prefix length are both required.

    Args:
        text: CIDR text such as "192.168.1.0/24".

    Returns:
        A tuple (network, prefix) of two ints.

    Raises:
        ValueError: If the slash is missing, the prefix is not a number from 0
            to 32, or the address is not valid.

    >>> parse_cidr("10.1.2.3/8")
    (167772160, 8)
    >>> parse_cidr("192.168.1.0/24")
    (3232235776, 24)
    """
    address, slash, bits = text.partition("/")
    if not slash or not (bits.isascii() and bits.isdigit()) or int(bits) > 32:
        raise ValueError("bad CIDR text: %r" % text)
    prefix = int(bits)
    mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF
    return _to_int(address) & mask, prefix


def usable_hosts(prefix):
    """Count the host addresses that can be assigned in a block.

    For prefixes from 0 to 30 the network address and the broadcast address
    are not usable, so the count is the block size minus 2. A /31 is a
    point-to-point link and has 2 usable addresses. A /32 is a single host and
    has 1.

    Args:
        prefix: The prefix length, an int from 0 to 32.

    Returns:
        The number of usable addresses as an int.

    Raises:
        ValueError: If prefix is outside 0 to 32.

    >>> usable_hosts(24)
    254
    >>> usable_hosts(30)
    2
    """
    if not 0 <= prefix <= 32:
        raise ValueError("prefix must be 0 to 32")
    if prefix == 32:
        return 1
    if prefix == 31:
        return 2
    return 2 ** (32 - prefix) - 2


def hosts_to_prefix(count):
    """Find the longest prefix whose block can hold a number of hosts.

    The block must offer at least count usable addresses, as counted by
    usable_hosts, so the network and broadcast addresses are not available
    for hosts. One host fits a /32 and two hosts fit a /31.

    Args:
        count: The number of hosts to place, an int of at least 1.

    Returns:
        The prefix length as an int from 0 to 32.

    Raises:
        ValueError: If count is below 1 or more than a /0 can hold.

    >>> hosts_to_prefix(100)
    25
    >>> hosts_to_prefix(254)
    24
    """
    if count < 1:
        raise ValueError("count must be at least 1")
    for prefix in range(32, -1, -1):
        if usable_hosts(prefix) >= count:
            return prefix
    raise ValueError("too many hosts")


def cidr_overlap(first, second):
    """Tell whether two CIDR blocks share at least one address.

    Both blocks are given as CIDR text. Blocks that are next to each other
    without a common address, such as 10.0.0.0/24 and 10.0.1.0/24, do not
    overlap. A block overlaps itself and any block that contains it.

    Args:
        first: CIDR text of the first block.
        second: CIDR text of the second block.

    Returns:
        True if the blocks overlap and False otherwise.

    Raises:
        ValueError: If either text is not valid CIDR text.

    >>> cidr_overlap("10.0.0.0/8", "10.5.0.0/16")
    True
    >>> cidr_overlap("10.0.0.0/24", "10.0.1.0/24")
    False
    """
    low_a, bits_a = parse_cidr(first)
    low_b, bits_b = parse_cidr(second)
    size_a, size_b = 2 ** (32 - bits_a), 2 ** (32 - bits_b)
    return low_a < low_b + size_b and low_b < low_a + size_a
