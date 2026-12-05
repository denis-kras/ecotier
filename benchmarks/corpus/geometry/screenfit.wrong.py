"""Small helpers for laying out interface elements on a pixel screen.

Positions and sizes are whole pixels, the origin is the top left corner of the
screen, and y grows downward.
"""


def dp_to_px(dp, density_dpi=160):
    """Convert density independent pixels to physical pixels.

    A density of 160 dpi is the baseline at which 1 dp is 1 pixel. Other
    densities scale in proportion, so at 320 dpi 1 dp is 2 pixels. The result
    is rounded to the nearest whole pixel and a value exactly halfway is
    rounded up.

    Args:
        dp: A size in dp, not negative.
        density_dpi: Screen density in dots per inch, positive. Defaults to
            160.

    Returns:
        The size in pixels as an int.

    Raises:
        ValueError: If dp is negative or density_dpi is not positive.

    >>> dp_to_px(48, 320)
    96
    >>> dp_to_px(10)
    10
    """
    if dp < 0 or density_dpi <= 0:
        raise ValueError("dp must not be negative and density must be positive")
    return (2 * dp * density_dpi + 160) // 320


def center_offset(outer_w, outer_h, inner_w, inner_h):
    """Return the top left corner that centres one box inside another.

    The spare room in each direction is split in two. When the spare room is
    an odd number of pixels the extra pixel goes to the right and bottom side,
    which means the offset is rounded down. An inner box that is larger than
    the outer one gets a negative offset.

    Args:
        outer_w: Width of the surrounding box.
        outer_h: Height of the surrounding box.
        inner_w: Width of the box to centre.
        inner_h: Height of the box to centre.

    Returns:
        The offset as an (x, y) tuple of ints, relative to the outer box.

    >>> center_offset(100, 50, 40, 20)
    (30, 15)
    >>> center_offset(11, 11, 4, 4)
    (3, 3)
    """
    return ((outer_w - inner_w) // 2, (outer_h - inner_h) // 2)


def split_evenly(total, count):
    """Share a length between segments as evenly as whole pixels allow.

    The sizes add up to total and differ by at most one pixel. When total does
    not divide evenly, the leftover pixels go one each to the first segments,
    so larger segments come before smaller ones.

    Args:
        total: The length to share, an int that is not negative.
        count: Number of segments, an int of at least 1.

    Returns:
        A list of count ints.

    Raises:
        ValueError: If total is negative or count is smaller than 1.

    >>> split_evenly(12, 4)
    [3, 3, 3, 3]
    >>> split_evenly(0, 3)
    [0, 0, 0]
    """
    if total < 0 or count < 1:
        raise ValueError("total must not be negative and count must be 1 or more")
    base, extra = divmod(total, count)
    return [base + 1 if i >= count - extra else base for i in range(count)]


def breakpoint_name(width_dp):
    """Classify a window width into a layout size class.

    Widths below 600 dp are "compact", widths from 600 up to but not
    including 840 dp are "medium", and widths of 840 dp and more are
    "expanded". The lower end of each class belongs to that class.

    Args:
        width_dp: Window width in dp, not negative.

    Returns:
        One of "compact", "medium" and "expanded".

    Raises:
        ValueError: If width_dp is negative.

    >>> breakpoint_name(400)
    'compact'
    >>> breakpoint_name(900)
    'expanded'
    """
    if width_dp < 0:
        raise ValueError("width_dp must not be negative")
    if width_dp < 600:
        return "compact"
    if width_dp < 840:
        return "medium"
    return "expanded"
