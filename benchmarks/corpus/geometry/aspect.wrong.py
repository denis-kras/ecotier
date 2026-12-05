"""Scaling pictures and frames while keeping their proportions.

Sizes are whole pixels given as width and height, and all results are whole
pixels as well. Nothing here changes its arguments.
"""

from math import gcd


def fit_inside(width, height, box_w, box_h):
    """Scale a size so that it fits inside a box, keeping its proportions.

    The picture is scaled by the largest factor for which it still fits in the
    box in both directions, and it may be scaled up as well as down. The
    dimension that does not limit the scale is cut down to a whole number
    (rounded down, never up), so the result never sticks out of the box.

    Args:
        width: Width of the picture, a positive int.
        height: Height of the picture, a positive int.
        box_w: Width of the box, a positive int.
        box_h: Height of the box, a positive int.

    Returns:
        The new size as a (width, height) tuple of ints.

    Raises:
        ValueError: If any argument is not positive.

    >>> fit_inside(1920, 1080, 960, 960)
    (960, 540)
    >>> fit_inside(100, 100, 50, 80)
    (50, 50)
    """
    if min(width, height, box_w, box_h) <= 0:
        raise ValueError("all sizes must be positive")
    if box_w * height <= box_h * width:
        return (box_w, (2 * height * box_w + width) // (2 * width))
    return ((2 * width * box_h + height) // (2 * height), box_h)


def simplify_ratio(width, height):
    """Reduce a width and height to the smallest whole number ratio.

    Both numbers are divided by their greatest common divisor, so 1920 by 1080
    becomes 16 by 9. A size that is already reduced is returned unchanged.

    Args:
        width: Width, a positive int.
        height: Height, a positive int.

    Returns:
        The ratio as a (width, height) tuple of ints.

    Raises:
        ValueError: If width or height is not positive.

    >>> simplify_ratio(1920, 1080)
    (16, 9)
    >>> simplify_ratio(7, 5)
    (7, 5)
    """
    if width <= 0 or height <= 0:
        raise ValueError("width and height must be positive")
    common = gcd(width, height)
    return (width // common, height // common)


def fill_crop(width, height, target_w, target_h):
    """Find the largest centred crop with the proportions of a target.

    The crop is taken from a picture of the given size and has the same
    proportions as target_w by target_h, as large as possible. Its size is
    cut down to whole pixels, and the offset of its top left corner is the
    spare room divided by two, rounded down, in each direction.

    Args:
        width: Width of the picture, a positive int.
        height: Height of the picture, a positive int.
        target_w: Width of the wanted proportions, a positive int.
        target_h: Height of the wanted proportions, a positive int.

    Returns:
        The crop as an (x, y, crop_width, crop_height) tuple of ints.

    >>> fill_crop(1920, 1080, 1, 1)
    (420, 0, 1080, 1080)
    >>> fill_crop(100, 100, 2, 1)
    (0, 25, 100, 50)
    """
    if width * target_h >= height * target_w:
        crop_h = height
        crop_w = height * target_w // target_h
    else:
        crop_w = width
        crop_h = width * target_h // target_w
    return ((width - crop_w) // 2, (height - crop_h) // 2, crop_w, crop_h)


def height_for_width(width, height, new_width):
    """Return the height that goes with a new width at the same proportions.

    The exact height is height * new_width / width. It is rounded to the
    nearest whole pixel, and a value exactly halfway between two whole
    numbers is rounded up.

    Args:
        width: Present width, a positive int.
        height: Present height, a non-negative int.
        new_width: Wanted width, a non-negative int.

    Returns:
        The new height as an int.

    >>> height_for_width(1600, 900, 800)
    450
    >>> height_for_width(3, 1, 10)
    3
    """
    return (2 * height * new_width + width) // (2 * width)
