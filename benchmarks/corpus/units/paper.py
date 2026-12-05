"""ISO A-series paper sizes and a few print conversions.

Sizes are whole millimeters, given as (width, height) in portrait position.
Series numbers run from 0 (the biggest) to 10.
"""

_A0 = (841, 1189)


def a_series_mm(number):
    """Return the portrait size of an A-series sheet in millimeters.

    A0 is 841 by 1189 mm. Each next number is made by cutting the long side of
    the previous sheet in half, rounding down to a whole millimeter, so A4 is
    210 by 297 mm.

    Args:
        number: The series number, an int from 0 to 10.

    Returns:
        A tuple (width, height) of ints with width not above height.

    Raises:
        ValueError: If number is outside 0 to 10.

    >>> a_series_mm(4)
    (210, 297)
    >>> a_series_mm(0)
    (841, 1189)
    """
    if not 0 <= number <= 10:
        raise ValueError("number must be from 0 to 10")
    width, height = _A0
    for _ in range(number):
        width, height = height // 2, width
    return (width, height)


def fits_on_sheet(item_width_mm, item_height_mm, sheet_number):
    """Tell whether a rectangle fits on an A-series sheet.

    The item may be turned by 90 degrees, so it fits when it fits in the sheet
    as given or with its width and height swapped. An item that is exactly as
    big as the sheet fits.

    Args:
        item_width_mm: Item width in millimeters, a positive number.
        item_height_mm: Item height in millimeters, a positive number.
        sheet_number: The series number of the sheet, an int from 0 to 10.

    Returns:
        True if the item fits and False otherwise.

    Raises:
        ValueError: If a size is not positive or the sheet number is invalid.

    >>> fits_on_sheet(200, 290, 4)
    True
    >>> fits_on_sheet(300, 400, 4)
    False
    """
    if item_width_mm <= 0 or item_height_mm <= 0:
        raise ValueError("sizes must be positive")
    width, height = a_series_mm(sheet_number)
    upright = item_width_mm <= width and item_height_mm <= height
    turned = item_height_mm <= width and item_width_mm <= height
    return upright or turned


def pages_per_sheet(page_number, sheet_number):
    """Count the pages of one A size that are cut from a bigger A sheet.

    Each step down in series number doubles the count, so the answer is 2 to
    the power of page_number minus sheet_number. Equal numbers give 1.

    Args:
        page_number: Series number of the small page, an int from 0 to 10.
        sheet_number: Series number of the sheet, an int from 0 to 10, not
            above page_number.

    Returns:
        The number of pages per sheet as an int.

    Raises:
        ValueError: If a number is outside 0 to 10 or sheet_number is above
            page_number.

    >>> pages_per_sheet(5, 3)
    4
    >>> pages_per_sheet(4, 4)
    1
    """
    if not 0 <= sheet_number <= page_number <= 10:
        raise ValueError("need 0 <= sheet_number <= page_number <= 10")
    return 2 ** (page_number - sheet_number)


def mm_to_points(millimeters):
    """Convert millimeters to PostScript points.

    A point is 1/72 inch and an inch is 25.4 mm. The result is rounded to the
    nearest whole point; exactly halfway is rounded up.

    Args:
        millimeters: A length in millimeters, not negative.

    Returns:
        The length in points as an int.

    Raises:
        ValueError: If millimeters is negative.

    >>> mm_to_points(210)
    595
    >>> mm_to_points(25.4)
    72
    """
    if millimeters < 0:
        raise ValueError("millimeters must not be negative")
    return int(millimeters * 72 / 25.4 + 0.5)
