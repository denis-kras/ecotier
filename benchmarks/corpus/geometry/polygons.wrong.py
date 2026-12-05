"""Simple polygons described by a list of (x, y) vertices.

Vertices are listed in order around the outline and the last vertex is not
repeated. The y axis points up, as in a maths textbook.
"""

import math


def _edges(points):
    """Yield each edge as a pair of vertices, ending with the closing edge."""
    for i, start in enumerate(points):
        yield start, points[(i + 1) % len(points)]


def shoelace_area(points):
    """Return the area enclosed by a polygon, using the shoelace formula.

    The area is never negative, whichever way the vertices run around the
    outline. A list with fewer than 3 vertices encloses nothing and has an
    area of 0.0.

    Args:
        points: A list of (x, y) vertices.

    Returns:
        The enclosed area as a float.

    >>> shoelace_area([(0, 0), (4, 0), (4, 3), (0, 3)])
    12.0
    >>> shoelace_area([(0, 0), (5, 5)])
    0.0
    """
    if len(points) < 3:
        return 0.0
    twice = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in _edges(points))
    return abs(twice) / 2.0


def ring_length(points, closed=None):
    """Return the length of the path through the vertices.

    When closed is True, or when it is not given, the path also runs from the
    last vertex back to the first one, so the result is the perimeter. When
    closed is False only the segments between consecutive vertices count.
    A list with fewer than 2 vertices has a length of 0.0.

    Args:
        points: A list of (x, y) vertices.
        closed: True for a closed outline, False for an open path, or None
            to use the default of a closed outline.

    Returns:
        The length as a float.

    >>> ring_length([(0, 0), (3, 0), (3, 4)], closed=True)
    12.0
    >>> ring_length([(0, 0), (3, 0), (3, 4)], closed=False)
    7.0
    """
    if closed is None:
        closed = False
    if len(points) < 2:
        return 0.0
    segments = list(_edges(points))
    if not closed:
        segments = segments[:-1]
    return sum(math.hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in segments)


def winding_direction(points):
    """Name the direction in which the vertices go around the outline.

    The answer is "ccw" for counter-clockwise (positive signed area with the
    y axis up), "cw" for clockwise (negative signed area), and "flat" when
    the signed area is exactly 0 or there are fewer than 3 vertices.

    Args:
        points: A list of (x, y) vertices.

    Returns:
        One of "ccw", "cw" and "flat".

    >>> winding_direction([(0, 0), (2, 0), (2, 2)])
    'ccw'
    >>> winding_direction([(0, 0), (2, 2), (2, 0)])
    'cw'
    """
    if len(points) < 3:
        return "flat"
    twice = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in _edges(points))
    if twice > 0:
        return "ccw"
    if twice < 0:
        return "cw"
    return "flat"


def inside_polygon(points, px, py):
    """Tell whether a point is inside a polygon, by the even-odd rule.

    A ray is cast from the point towards positive x. An edge is crossed when
    one end is strictly above the point's y and the other end is at or below
    it, and the crossing lies strictly to the right of the point. The point
    is inside when the number of crossed edges is odd. Points on the outline
    are not given a defined answer.

    Args:
        points: A list of (x, y) vertices.
        px: Horizontal position of the point.
        py: Vertical position of the point.

    Returns:
        True when the point is inside and False otherwise.

    >>> inside_polygon([(0, 0), (4, 0), (4, 4), (0, 4)], 2, 2)
    True
    >>> inside_polygon([(0, 0), (4, 0), (4, 4), (0, 4)], 9, 2)
    False
    """
    crossings = 0
    for (x1, y1), (x2, y2) in _edges(points):
        if (y1 > py) != (y2 > py):
            cross_x = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if cross_x > px:
                crossings += 1
    return crossings % 2 == 1
