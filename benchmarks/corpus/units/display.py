"""Screen geometry: pixel density, aspect ratios and scaling.

Pixel sizes are positive ints and diagonals are in inches. Nothing here talks
to a display.
"""
import math


def pixels_per_inch(width_px, height_px, diagonal_in):
    """Return the pixel density of a screen.

    The density is the length of the pixel diagonal, sqrt(width squared plus
    height squared), divided by the diagonal in inches, rounded to 1 decimal
    with Python's round.

    Args:
        width_px: Horizontal pixels, a positive int.
        height_px: Vertical pixels, a positive int.
        diagonal_in: Screen diagonal in inches, a positive number.

    Returns:
        The pixels per inch as a float.

    Raises:
        ValueError: If an argument is not positive.

    >>> pixels_per_inch(1920, 1080, 24)
    91.8
    >>> pixels_per_inch(3, 4, 5)
    1.0
    """
    if width_px <= 0 or height_px <= 0 or diagonal_in <= 0:
        raise ValueError("arguments must be positive")
    return round(math.hypot(width_px, height_px) / diagonal_in, 1)


def aspect_ratio(width_px, height_px):
    """Return the aspect ratio as reduced text "width:height".

    Both numbers are divided by their greatest common divisor, so 1920 by 1080
    gives "16:9". The width comes first, also for portrait screens.

    Args:
        width_px: Horizontal pixels, a positive int.
        height_px: Vertical pixels, a positive int.

    Returns:
        The ratio text.

    Raises:
        ValueError: If a size is not positive.

    >>> aspect_ratio(1920, 1080)
    '16:9'
    >>> aspect_ratio(800, 800)
    '1:1'
    """
    if width_px <= 0 or height_px <= 0:
        raise ValueError("sizes must be positive")
    divisor = math.gcd(width_px, height_px)
    return f"{width_px // divisor}:{height_px // divisor}"


def scale_to_width(width_px, height_px, new_width_px):
    """Return the height of an image that is resized to a new width.

    The exact height is height_px * new_width_px / width_px. Video encoders
    want even sizes, so the result is the nearest even integer; an exact tie
    between two even integers goes to the larger one.

    Args:
        width_px: Original width, a positive int.
        height_px: Original height, a positive int.
        new_width_px: Wanted width, a positive int.

    Returns:
        The new height as an even int.

    Raises:
        ValueError: If an argument is not positive.

    >>> scale_to_width(1920, 1080, 1280)
    720
    >>> scale_to_width(100, 100, 50)
    50
    """
    if width_px <= 0 or height_px <= 0 or new_width_px <= 0:
        raise ValueError("arguments must be positive")
    exact = height_px * new_width_px / width_px
    return math.floor(exact / 2 + 0.5) * 2


def dp_to_px(dp, density_dpi):
    """Convert density independent pixels to physical pixels.

    A dp is 1/160 inch, so the result is dp times density_dpi divided by 160,
    rounded to the nearest whole pixel with halves rounded up.

    Args:
        dp: Size in dp, not negative.
        density_dpi: Screen density in dots per inch, a positive int.

    Returns:
        The size in pixels as an int.

    Raises:
        ValueError: If dp is negative or density_dpi is not positive.

    >>> dp_to_px(16, 320)
    32
    >>> dp_to_px(10, 240)
    15
    """
    if dp < 0 or density_dpi <= 0:
        raise ValueError("dp must not be negative and density must be positive")
    return math.floor(dp * density_dpi / 160 + 0.5)
