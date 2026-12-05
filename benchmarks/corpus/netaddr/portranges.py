"""Port numbers and port ranges written as text such as "80" or "8000-8080".

All range bounds are inclusive and valid ports run from 1 to 65535. A range
is a tuple (low, high) of two ints.
"""


def parse_port_spec(text):
    """Parse a port or a port range into inclusive bounds.

    "80" means the range (80, 80) and "8000-8080" means (8000, 8080).
    Whitespace around the text and around the dash is ignored. Both bounds
    must be from 1 to 65535 and the low bound must not be larger than the
    high bound.

    Args:
        text: A single port or two ports joined by a dash.

    Returns:
        A tuple (low, high) of two ints.

    Raises:
        ValueError: If a bound is not a decimal number, a bound is outside
            1 to 65535, or the range is reversed.

    >>> parse_port_spec("443")
    (443, 443)
    >>> parse_port_spec("8000 - 8080")
    (8000, 8080)
    """
    low_text, dash, high_text = text.strip().partition("-")
    if not dash:
        high_text = low_text
    bounds = []
    for piece in (low_text, high_text):
        piece = piece.strip()
        if not (piece.isascii() and piece.isdigit()):
            raise ValueError("not a port: %r" % piece)
        port = int(piece)
        if not 1 <= port <= 65535:
            raise ValueError("port out of range: %d" % port)
        bounds.append(port)
    if bounds[0] > bounds[1]:
        raise ValueError("range is reversed")
    return bounds[0], bounds[1]


def merge_port_ranges(ranges):
    """Combine port ranges into the smallest sorted list of ranges.

    Ranges that overlap are merged. Ranges that touch, where one ends at 90
    and the next starts at 91, are merged as well because no port lies between
    them. The result is sorted by low bound and the input is not changed.

    Args:
        ranges: An iterable of (low, high) tuples with low <= high.

    Returns:
        A list of (low, high) tuples, sorted and without overlaps or touching.

    >>> merge_port_ranges([(80, 90), (85, 100)])
    [(80, 100)]
    >>> merge_port_ranges([(200, 300), (1, 10)])
    [(1, 10), (200, 300)]
    """
    merged = []
    for low, high in sorted(ranges):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def classify_port(port):
    """Name the registry class of a port number.

    Ports 1 to 1023 are "well-known", ports 1024 to 49151 are "registered"
    and ports 49152 to 65535 are "dynamic". Each class includes both of its
    end points.

    Args:
        port: The port number, an int.

    Returns:
        One of "well-known", "registered" and "dynamic".

    Raises:
        ValueError: If port is below 1 or above 65535.

    >>> classify_port(22)
    'well-known'
    >>> classify_port(50000)
    'dynamic'
    """
    if not 1 <= port <= 65535:
        raise ValueError("port out of range")
    if port <= 1023:
        return "well-known"
    if port <= 49151:
        return "registered"
    return "dynamic"


def port_in_ranges(ranges, port):
    """Tell whether a port lies inside any of the given ranges.

    A port equal to the low or the high bound of a range is inside that
    range. An empty collection of ranges contains no port.

    Args:
        ranges: An iterable of (low, high) tuples.
        port: The port number to look for.

    Returns:
        True if some range contains the port, False otherwise.

    >>> port_in_ranges([(80, 80), (8000, 8100)], 8050)
    True
    >>> port_in_ranges([(80, 80)], 81)
    False
    """
    return any(low <= port <= high for low, high in ranges)
