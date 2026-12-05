"""Allow and deny rules for IPv4 addresses, done with plain integers.

Addresses are dotted text such as "10.0.0.7" and networks are written in
CIDR form such as "10.0.0.0/24". Only IPv4 is handled.
"""


def ip_to_int(addr):
    """Convert a dotted IPv4 address to a single integer.

    The address must have exactly four parts separated by dots. Each part is
    a decimal number from 0 to 255 written with digits only. The first part
    is the most significant byte, so "0.0.1.0" is 256.

    Args:
        addr: The address text, a str.

    Returns:
        The address as an int from 0 to 4294967295.

    Raises:
        ValueError: If the text is not a valid dotted address.

    >>> ip_to_int("0.0.1.0")
    256
    >>> ip_to_int("10.0.0.1")
    167772161
    """
    parts = addr.split(".")
    if len(parts) != 4:
        raise ValueError("need four parts: %r" % (addr,))
    value = 0
    for part in parts:
        if not part.isdigit() or not part.isascii() or int(part) > 255:
            raise ValueError("bad part %r in %r" % (part, addr))
        value = value * 256 + int(part)
    return value


def in_cidr(addr, cidr):
    """Tell whether an address belongs to a CIDR network.

    The network is an address, a slash and a prefix length from 0 to 32. An
    address belongs when its first prefix-length bits equal those of the
    network address, and the bits of the network address after the prefix are
    not looked at. A prefix of 0 matches every address and a prefix of 32
    matches one address only.

    Args:
        addr: The address text to test.
        cidr: The network text such as "192.168.1.0/24".

    Returns:
        True when the address is inside the network and False otherwise.

    Raises:
        ValueError: If the address or the network text is not valid.

    >>> in_cidr("192.168.1.77", "192.168.1.0/24")
    True
    >>> in_cidr("192.168.2.1", "192.168.1.0/24")
    False
    """
    net, _, prefix = cidr.partition("/")
    if not prefix.isdigit() or int(prefix) > 32:
        raise ValueError("bad prefix in %r" % (cidr,))
    shift = 32 - int(prefix)
    return ip_to_int(addr) >> shift == ip_to_int(net) >> shift


def is_ip_allowed(addr, allow, deny):
    """Apply an allow list and a deny list to an address.

    A match in the deny list always refuses the address, even when the allow
    list matches too. Otherwise the address is accepted when it matches the
    allow list. An empty allow list accepts every address that is not denied.

    Args:
        addr: The address text to test.
        allow: A list of CIDR networks, possibly empty.
        deny: A list of CIDR networks, possibly empty.

    Returns:
        True when the address may connect and False otherwise.

    >>> is_ip_allowed("10.1.2.3", ["10.0.0.0/8"], [])
    True
    >>> is_ip_allowed("10.1.2.3", ["10.0.0.0/8"], ["10.1.0.0/16"])
    False
    """
    if any(in_cidr(addr, net) for net in deny):
        return False
    if not allow:
        return True
    return any(in_cidr(addr, net) for net in allow)


def best_match(addr, cidrs):
    """Pick the most specific network that contains an address.

    Among the networks that contain the address the one with the longest
    prefix wins. When two matching networks have the same prefix length the
    one that comes first in the list wins. When no network matches the
    result is None.

    Args:
        addr: The address text to test.
        cidrs: A list of CIDR network strings, possibly empty.

    Returns:
        The winning network string, or None.

    >>> best_match("10.1.2.3", ["10.0.0.0/8", "10.1.0.0/16"])
    '10.1.0.0/16'
    >>> best_match("8.8.8.8", ["10.0.0.0/8"]) is None
    True
    """
    winner = None
    winner_len = -1
    for cidr in cidrs:
        length = int(cidr.partition("/")[2])
        if in_cidr(addr, cidr) and length >= winner_len:
            winner, winner_len = cidr, length
    return winner
