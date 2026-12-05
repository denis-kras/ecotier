"""Colour mixing on 8-bit red, green and blue channels.

A colour is a tuple of three ints from 0 to 255. Hex codes look like "#ff8800".
"""

import re

_HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex(code):
    """Convert a hex colour code to an (r, g, b) tuple.

    The code has six hex digits, or three as a shorthand in which every digit
    is doubled, so "f80" means "ff8800". The leading "#" is optional, the
    digits may be in either case and surrounding whitespace is ignored.

    Args:
        code: The colour code as a string.

    Returns:
        A tuple of three ints from 0 to 255.

    Raises:
        ValueError: If the code is not valid.

    >>> parse_hex("#ff8800")
    (255, 136, 0)
    >>> parse_hex("0F8")
    (0, 255, 136)
    """
    match = _HEX.match(code.strip())
    if match is None:
        raise ValueError("not a colour code: " + repr(code))
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(ch * 2 for ch in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(red, green, blue):
    """Convert red, green and blue values to a hex colour code.

    Each channel is first clamped into the range 0 to 255: a value below 0
    counts as 0 and a value above 255 counts as 255. The code is "#" followed
    by six lower case hex digits.

    Args:
        red: The red channel, an int.
        green: The green channel, an int.
        blue: The blue channel, an int.

    Returns:
        The colour code as a string.

    >>> to_hex(255, 136, 0)
    '#ff8800'
    >>> to_hex(0, 0, 0)
    '#000000'
    """
    channels = [max(0, min(255, value)) for value in (red, green, blue)]
    return "#" + "".join(f"{value:02x}" for value in channels)


def mix(first, second, weight=0.5):
    """Blend two colours channel by channel.

    The weight is the share of the second colour: 0 gives the first colour and
    1 gives the second. Each channel is first * (1 - weight) + second * weight,
    rounded to the nearest int with halves rounded up.

    Args:
        first: The first colour, a tuple of three ints.
        second: The second colour, a tuple of three ints.
        weight: The share of the second colour, from 0 to 1. Defaults to 0.5.

    Returns:
        The mixed colour as a tuple of three ints.

    Raises:
        ValueError: If weight is below 0 or above 1.

    >>> mix((255, 0, 0), (0, 0, 255))
    (128, 0, 128)
    >>> mix((0, 0, 0), (200, 100, 50), 0.25)
    (50, 25, 13)
    """
    if weight < 0 or weight > 1:
        raise ValueError("weight must be between 0 and 1")
    return tuple(int(a * (1 - weight) + b * weight + 0.5) for a, b in zip(first, second))


def brightness(rgb):
    """Return the perceived brightness of a colour from 0 to 255.

    The brightness is 0.299 times red plus 0.587 times green plus 0.114 times
    blue, rounded to the nearest int with halves rounded up.

    Args:
        rgb: The colour, a tuple of three ints from 0 to 255.

    Returns:
        The brightness as an int.

    >>> brightness((255, 255, 255))
    255
    >>> brightness((255, 0, 0))
    76
    """
    red, green, blue = rgb
    return (299 * red + 587 * green + 114 * blue + 500) // 1000
