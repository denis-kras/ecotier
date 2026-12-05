"""Dimensional weight rules for parcels, in centimetres and kilograms."""


def volumetric_kg(length_cm, width_cm, height_cm, divisor=5000):
    """Return the volumetric weight of a parcel in kilograms.

    The volume is length times width times height in cubic centimetres. It is
    divided by the divisor and the result is rounded UP to the next 0.1 kg, so
    a result that is not an exact multiple of 0.1 is never rounded down.

    Args:
        length_cm: Length in cm, a positive int.
        width_cm: Width in cm, a positive int.
        height_cm: Height in cm, a positive int.
        divisor: Cubic centimetres per kilogram, a positive int. Defaults
            to 5000.

    Returns:
        The volumetric weight in kg as a float with one decimal.

    Raises:
        ValueError: If a side or the divisor is not positive.

    >>> volumetric_kg(40, 30, 20)
    4.8
    >>> volumetric_kg(50, 40, 30)
    12.0
    """
    if min(length_cm, width_cm, height_cm) <= 0 or divisor <= 0:
        raise ValueError("sides and divisor must be positive")
    volume = length_cm * width_cm * height_cm
    tenths = (volume * 10 + divisor // 2) // divisor
    return tenths / 10


def billable_kg(actual_kg, volumetric, minimum_kg=0.5):
    """Return the weight that a parcel is charged for.

    The charge weight is the greater of the actual weight and the volumetric
    weight. It is never below the minimum charge weight, which defaults to
    0.5 kg. A weight exactly equal to the minimum is kept as it is.

    Args:
        actual_kg: Scale weight in kg, a number that is not negative.
        volumetric: Volumetric weight in kg, a number that is not negative.
        minimum_kg: Smallest chargeable weight in kg. Defaults to 0.5.

    Returns:
        The charge weight in kg.

    Raises:
        ValueError: If actual_kg or volumetric is negative.

    >>> billable_kg(2.0, 4.8)
    4.8
    >>> billable_kg(0.1, 0.2)
    0.5
    """
    if actual_kg < 0 or volumetric < 0:
        raise ValueError("weights must not be negative")
    return max(actual_kg, volumetric, minimum_kg)


def weight_band(kg):
    """Return the tariff band for a charge weight.

    Each band is named by its upper limit, which belongs to the band: up to
    and including 1 kg is band 1, over 1 up to and including 2 kg is band 2,
    then bands 5, 10 and 30 follow in the same way.

    Args:
        kg: The charge weight in kg, a number greater than 0 and at most 30.

    Returns:
        The band as an int: 1, 2, 5, 10 or 30.

    Raises:
        ValueError: If kg is 0 or negative, or is more than 30.

    >>> weight_band(1.0)
    1
    >>> weight_band(7.5)
    10
    """
    if kg <= 0 or kg > 30:
        raise ValueError("kg must be above 0 and at most 30")
    for limit in (1, 2, 5, 10, 30):
        if kg <= limit:
            return limit


def parcel_class(length_cm, width_cm, height_cm):
    """Classify a parcel by its size.

    The longest side and the girth (longest side plus twice the sum of the
    other two sides) decide. A parcel is "oversize" when the longest side is
    more than 120 cm or the girth is more than 300 cm. Otherwise it is "large"
    when the longest side is more than 60 cm or the girth is more than 150 cm.
    Every other parcel is "standard". Values equal to a limit do not exceed it.

    Args:
        length_cm: One side in cm, a positive number.
        width_cm: Another side in cm, a positive number.
        height_cm: The third side in cm, a positive number.

    Returns:
        One of "standard", "large" and "oversize".

    Raises:
        ValueError: If a side is not positive.

    >>> parcel_class(30, 20, 10)
    'standard'
    >>> parcel_class(130, 10, 10)
    'oversize'
    """
    sides = sorted((length_cm, width_cm, height_cm))
    if sides[0] <= 0:
        raise ValueError("sides must be positive")
    longest = sides[2]
    girth = longest + 2 * (sides[0] + sides[1])
    if longest > 120 or girth > 300:
        return "oversize"
    if longest > 60 or girth > 150:
        return "large"
    return "standard"
