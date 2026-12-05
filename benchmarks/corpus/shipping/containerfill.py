"""Sea container capacity: volume, payload and how many containers a load needs."""

import math

_VOLUME_M3 = {"20ft": 33.0, "40ft": 67.0, "40hc": 76.0}
_PAYLOAD_KG = {"20ft": 28000, "40ft": 26500, "40hc": 26500}


def _kind_key(kind):
    key = kind.strip().lower()
    if key not in _VOLUME_M3:
        raise ValueError("unknown container kind: " + kind)
    return key


def container_volume_m3(kind):
    """Return the nominal inside volume of a container in cubic metres.

    The kinds are "20ft" (33.0), "40ft" (67.0) and "40hc" (76.0). The kind is
    matched ignoring upper or lower case and ignoring spaces around it.

    Args:
        kind: The container kind as text.

    Returns:
        The volume in cubic metres as a float.

    Raises:
        ValueError: If the kind is not one of the three kinds.

    >>> container_volume_m3("20ft")
    33.0
    >>> container_volume_m3(" 40HC ")
    76.0
    """
    return _VOLUME_M3[_kind_key(kind)]


def cartons_that_fit(kind, carton_m3, fill_ratio=None):
    """Return how many identical cartons fit into one container.

    Only the share of the volume given by the fill ratio can be used. The
    fill ratio defaults to 0.85. The count is the usable volume divided by the
    carton volume, rounded down to whole cartons.

    Args:
        kind: The container kind, as for container_volume_m3.
        carton_m3: Volume of one carton in cubic metres, above 0.
        fill_ratio: Usable share of the volume, above 0 and at most 1.
            Defaults to 0.85.

    Returns:
        The number of cartons as an int.

    Raises:
        ValueError: If the kind is unknown, the carton volume is not positive
            or the fill ratio is outside the range above 0 up to 1.

    >>> cartons_that_fit("20ft", 0.5, 1.0)
    66
    >>> cartons_that_fit("40ft", 1.0, 0.5)
    33
    """
    volume = _VOLUME_M3[_kind_key(kind)]
    if carton_m3 <= 0:
        raise ValueError("carton_m3 must be positive")
    if fill_ratio is None:
        fill_ratio = 0.85
    if not 0 < fill_ratio <= 1:
        raise ValueError("fill_ratio must be above 0 and at most 1")
    return int(volume * fill_ratio // carton_m3)


def payload_ok(kind, gross_kg):
    """Tell whether a cargo weight is within the container payload limit.

    The limits are 28000 kg for "20ft" and 26500 kg for "40ft" and "40hc". A
    cargo that weighs exactly the limit is accepted.

    Args:
        kind: The container kind, as for container_volume_m3.
        gross_kg: The cargo weight in kg, a number not negative.

    Returns:
        True when the cargo is within the limit, otherwise False.

    Raises:
        ValueError: If the kind is unknown or gross_kg is negative.

    >>> payload_ok("20ft", 28000)
    True
    >>> payload_ok("40ft", 27000)
    False
    """
    limit = _PAYLOAD_KG[_kind_key(kind)]
    if gross_kg < 0:
        raise ValueError("gross_kg must not be negative")
    return gross_kg <= limit


def containers_needed(total_m3, kind):
    """Return the number of containers needed for a total cargo volume.

    Only 90 percent of the nominal volume of a container is usable. The count
    is the total volume divided by the usable volume, rounded up. A total of 0
    needs 0 containers; any positive total needs at least 1.

    Args:
        total_m3: The cargo volume in cubic metres, not negative.
        kind: The container kind, as for container_volume_m3.

    Returns:
        The number of containers as an int.

    Raises:
        ValueError: If the kind is unknown or total_m3 is negative.

    >>> containers_needed(60.0, "20ft")
    3
    >>> containers_needed(29.0, "20ft")
    1
    """
    usable = _VOLUME_M3[_kind_key(kind)] * 0.9
    if total_m3 < 0:
        raise ValueError("total_m3 must not be negative")
    if total_m3 == 0:
        return 0
    return max(1, math.ceil(total_m3 / usable))
