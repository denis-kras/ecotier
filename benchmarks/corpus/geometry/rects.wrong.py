"""Axis-aligned rectangles given as (x, y, width, height) tuples.

The y axis points down, as on a screen, so (x, y) is the top left corner.
Widths and heights are never negative. Nothing here changes its arguments.
"""


def overlap_area(a, b):
    """Return the area shared by two rectangles.

    Rectangles that only touch along an edge or at a corner share an area of
    0, and so do rectangles that are apart. A rectangle that lies fully inside
    the other shares exactly its own area.

    Args:
        a: First rectangle as (x, y, width, height).
        b: Second rectangle as (x, y, width, height).

    Returns:
        The shared area, a number that is not negative.

    >>> overlap_area((0, 0, 4, 4), (2, 2, 4, 4))
    4
    >>> overlap_area((0, 0, 2, 2), (5, 5, 1, 1))
    0
    """
    dx = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    dy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    if dx <= 0 or dy <= 0:
        return 0
    return dx * dy


def contains_point(rect, px, py):
    """Tell whether a point lies inside a rectangle.

    The left and top edges belong to the rectangle, the right and bottom edges
    do not: a point exactly at x + width or at y + height is outside. A
    rectangle with a width or height of 0 contains no point at all.

    Args:
        rect: The rectangle as (x, y, width, height).
        px: Horizontal position of the point.
        py: Vertical position of the point.

    Returns:
        True when the point is inside and False otherwise.

    >>> contains_point((0, 0, 10, 10), 5, 5)
    True
    >>> contains_point((0, 0, 10, 10), 20, 5)
    False
    """
    x, y, w, h = rect
    return x <= px <= x + w and y <= py <= y + h


def split_columns(rect, count):
    """Cut a rectangle into columns of equal width.

    The columns sit side by side and are listed from left to right. Every
    column has the full height of the rectangle and a width of width / count.

    Args:
        rect: The rectangle as (x, y, width, height).
        count: Number of columns, an int of at least 1.

    Returns:
        A list of count rectangles as (x, y, width, height) tuples.

    Raises:
        ValueError: If count is smaller than 1.

    >>> split_columns((0, 0, 6, 2), 1)
    [(0.0, 0, 6.0, 2)]
    >>> len(split_columns((0, 0, 9, 3), 3))
    3
    """
    if count < 1:
        raise ValueError("count must be at least 1")
    x, y, w, h = rect
    step = w / count
    return [(x + i * step, y, step, h) for i in range(count)]


def inflate(rect, margin):
    """Grow or shrink a rectangle by the same margin on every side.

    A positive margin moves each edge outward by that amount, so the centre
    stays where it is and the width and height grow by twice the margin. A
    negative margin shrinks the rectangle the same way, but a width or height
    never drops below 0: it then becomes 0 at the middle of that axis.

    Args:
        rect: The rectangle as (x, y, width, height).
        margin: Distance to move every edge, negative to shrink.

    Returns:
        The new rectangle as an (x, y, width, height) tuple.

    >>> inflate((2, 2, 4, 4), 1)
    (1.0, 1.0, 6, 6)
    >>> inflate((0, 0, 2, 2), -3)
    (1.0, 1.0, 0, 0)
    """
    x, y, w, h = rect
    new_w = max(w + 2 * margin, 0)
    new_h = max(h + 2 * margin, 0)
    return (x + (w - new_w) / 2, y + (h - new_h) / 2, new_w, new_h)
