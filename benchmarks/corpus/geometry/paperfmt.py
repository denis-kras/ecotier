"""Paper sizes and page layout for printing, in millimetres and points.

A point is 1/72 of an inch and an inch is 25.4 millimetres. Page sizes are
given as width by height, in portrait orientation unless said otherwise.
"""

_PAPER_MM = {
    "A0": (841, 1189),
    "A1": (594, 841),
    "A2": (420, 594),
    "A3": (297, 420),
    "A4": (210, 297),
    "A5": (148, 210),
    "A6": (105, 148),
}


def paper_size_mm(name, landscape=False):
    """Return the size of an ISO A series paper sheet in millimetres.

    Names from "A0" to "A6" are known, in upper or lower case and with spaces
    around them ignored. The sheet is returned in portrait orientation, with
    the shorter side first, unless landscape is true, when the two numbers
    are swapped.

    Args:
        name: The paper name, for example "A4".
        landscape: True to get the sheet turned on its side. Defaults to
            False.

    Returns:
        The size as a (width, height) tuple of ints.

    Raises:
        ValueError: If the name is not one of A0 to A6.

    >>> paper_size_mm("A4")
    (210, 297)
    >>> paper_size_mm(" a5 ", landscape=True)
    (210, 148)
    """
    key = name.strip().upper()
    if key not in _PAPER_MM:
        raise ValueError("unknown paper name: %r" % (name,))
    width, height = _PAPER_MM[key]
    return (height, width) if landscape else (width, height)


def printable_area(width, height, margin):
    """Return the size of the page that is left inside the margins.

    The same margin is taken off all four sides, so the width and height each
    shrink by twice the margin. The margin is capped at a quarter of the
    shorter page side, which keeps at least half of every side. Margins of 0
    leave the page unchanged.

    Args:
        width: Page width, positive.
        height: Page height, positive.
        margin: Margin on each side, not negative.

    Returns:
        The printable size as a (width, height) tuple.

    Raises:
        ValueError: If width or height is not positive or margin is negative.

    >>> printable_area(210, 297, 10)
    (190, 277)
    >>> printable_area(100, 200, 0)
    (100, 200)
    """
    if width <= 0 or height <= 0 or margin < 0:
        raise ValueError("size must be positive and margin not negative")
    limit = min(width, height) / 4
    used = min(margin, limit)
    return (width - 2 * used, height - 2 * used)


def mm_to_points(mm):
    """Convert millimetres to typographic points.

    One inch is 25.4 mm and also 72 points. The value is rounded to two
    decimal places, so 1 mm gives 2.83.

    Args:
        mm: A length in millimetres, not negative.

    Returns:
        The length in points as a float.

    Raises:
        ValueError: If mm is negative.

    >>> mm_to_points(25.4)
    72.0
    >>> mm_to_points(0)
    0.0
    """
    if mm < 0:
        raise ValueError("mm must not be negative")
    return round(mm * 72 / 25.4, 2)


def booklet_pages(pages):
    """Return the number of page slots a folded booklet needs.

    A booklet is made of sheets that each carry four pages, two on the front
    and two on the back. A count that is not a multiple of four is rounded up
    to the next multiple of four, and the extra slots are left blank. Zero
    pages need no sheets at all.

    Args:
        pages: The number of real pages, an int that is not negative.

    Returns:
        The number of slots including blank ones, as an int.

    Raises:
        ValueError: If pages is negative.

    >>> booklet_pages(8)
    8
    >>> booklet_pages(0)
    0
    """
    if pages < 0:
        raise ValueError("pages must not be negative")
    return -(-pages // 4) * 4
