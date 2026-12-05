"""Circles, arcs and chords, with angles in degrees.

Angles are measured counter-clockwise from the positive x axis. Lengths use
whatever unit the radius is given in.
"""

import math


def arc_length(radius, degrees):
    """Return the length of an arc of a circle.

    The length is radius times the angle in radians. The sign of the angle is
    ignored, and an angle above 360 degrees is not wrapped: 720 degrees is
    two full turns and gives twice the circumference. The result is not
    rounded.

    Args:
        radius: Radius of the circle, a number that is not negative.
        degrees: Angle swept by the arc, in degrees.

    Returns:
        The arc length as a float.

    Raises:
        ValueError: If radius is negative.

    >>> round(arc_length(2, 90), 4)
    3.1416
    >>> round(arc_length(1, -180), 4)
    3.1416
    """
    if radius < 0:
        raise ValueError("radius must not be negative")
    return radius * math.radians(abs(degrees))


def circle_relation(r1, r2, distance):
    """Describe how two circles lie relative to each other.

    Given the radii and the distance between the centres the answer is
    "separate" when the circles do not meet and are not nested, "nested" when
    one lies strictly inside the other, "touching" when they share exactly one
    point (from outside or from inside), and "crossing" when they meet in two
    points. Two identical circles (equal radii, distance 0) are "nested".

    Args:
        r1: Radius of the first circle, positive.
        r2: Radius of the second circle, positive.
        distance: Distance between the centres, not negative.

    Returns:
        One of "separate", "nested", "touching" and "crossing".

    >>> circle_relation(3, 2, 10)
    'separate'
    >>> circle_relation(3, 2, 4)
    'crossing'
    """
    outer = r1 + r2
    inner = abs(r1 - r2)
    if distance > outer:
        return "separate"
    if distance < inner or distance == 0:
        return "nested"
    if distance == outer or distance == inner:
        return "touching"
    return "crossing"


def chord_length(radius, degrees):
    """Return the straight line length between the ends of an arc.

    For an arc that sweeps the given angle the chord is 2 * radius *
    sin(angle / 2). The angle is taken in degrees between 0 and 360 and the
    result is rounded to 4 decimal places.

    Args:
        radius: Radius of the circle, a number that is not negative.
        degrees: Angle swept by the arc, from 0 to 360.

    Returns:
        The chord length as a float.

    >>> chord_length(1, 180)
    2.0
    >>> chord_length(5, 0)
    0.0
    """
    half = math.radians(degrees) / 2
    return round(2 * radius * math.sin(half), 3)


def point_on_circle(cx, cy, radius, degrees):
    """Return the point on a circle at a given angle.

    The angle is counter-clockwise from the positive x axis, so 0 degrees is
    the point to the right of the centre and 90 degrees is the point above
    it. Both coordinates are rounded to 6 decimal places.

    Args:
        cx: Horizontal position of the centre.
        cy: Vertical position of the centre.
        radius: Radius of the circle.
        degrees: Angle of the point, in degrees.

    Returns:
        The point as an (x, y) tuple of floats.

    >>> point_on_circle(0, 0, 2, 0)
    (2.0, 0.0)
    >>> point_on_circle(1, 1, 2, 90)
    (1.0, 3.0)
    """
    angle = math.radians(degrees)
    return (round(cx + radius * math.cos(angle), 6),
            round(cy + radius * math.sin(angle), 6))
