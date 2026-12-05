"""Bounding boxes written as (min_x, min_y, max_x, max_y) tuples.

A box never has a maximum smaller than its minimum. A box whose maximum
equals its minimum in one direction is flat but still a valid box.
"""


def bounds_of_points(points):
    """Return the smallest box that holds every point.

    Points on the border of the result are inside it. A single point gives a
    box with zero width and zero height.

    Args:
        points: A non-empty list of (x, y) pairs.

    Returns:
        The box as a (min_x, min_y, max_x, max_y) tuple.

    Raises:
        ValueError: If points is empty.

    >>> bounds_of_points([(1, 5), (4, 2), (3, 3)])
    (1, 2, 4, 5)
    >>> bounds_of_points([(7, 7)])
    (7, 7, 7, 7)
    """
    if not points:
        raise ValueError("points must not be empty")
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def merge_boxes(boxes):
    """Return the smallest box that holds all the given boxes.

    The boxes may overlap, touch or lie far apart, and the order does not
    matter. An empty list has no boxes to hold, so the result is None.

    Args:
        boxes: A list of (min_x, min_y, max_x, max_y) boxes.

    Returns:
        The combined box as a tuple, or None when boxes is empty.

    >>> merge_boxes([(0, 0, 2, 2), (5, 1, 6, 8)])
    (0, 0, 6, 8)
    >>> merge_boxes([]) is None
    True
    """
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def box_intersection(a, b):
    """Return the region two boxes have in common.

    Boxes that only touch along an edge or at a corner do have a region in
    common: it is a flat box with zero width, zero height, or both. Only
    boxes that are clearly apart have none, and the result is then None.

    Args:
        a: First box as (min_x, min_y, max_x, max_y).
        b: Second box as (min_x, min_y, max_x, max_y).

    Returns:
        The shared box as a tuple, or None when the boxes are apart.

    >>> box_intersection((0, 0, 4, 4), (2, 1, 6, 3))
    (2, 1, 4, 3)
    >>> box_intersection((0, 0, 1, 1), (3, 3, 4, 4)) is None
    True
    """
    left = max(a[0], b[0])
    top = max(a[1], b[1])
    right = min(a[2], b[2])
    bottom = min(a[3], b[3])
    if left > right or top > bottom:
        return None
    return (left, top, right, bottom)


def expand_to_square(box):
    """Return the smallest square box that holds a box and shares its centre.

    The side of the square is the longer side of the box, so the box is grown
    along its shorter direction only, equally on both ends. A box that is
    already square keeps its size. The coordinates are returned as floats.

    Args:
        box: The box as (min_x, min_y, max_x, max_y).

    Returns:
        The square as a (min_x, min_y, max_x, max_y) tuple of floats.

    >>> expand_to_square((0, 0, 4, 4))
    (0.0, 0.0, 4.0, 4.0)
    >>> expand_to_square((2, 2, 2, 2))
    (2.0, 2.0, 2.0, 2.0)
    """
    x0, y0, x1, y1 = box
    side = max(x1 - x0, y1 - y0)
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    return (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
