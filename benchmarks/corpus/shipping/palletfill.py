"""Loading cartons onto a pallet: layers, counts, weight and fill level."""

_BASE_CM = 15


def boxes_per_layer(pallet_l, pallet_w, box_l, box_w):
    """Count the boxes that fit on one layer of a pallet.

    Boxes are laid in a plain grid with every box turned the same way. Both
    orientations are tried (box lengthwise, then turned by 90 degrees) and the
    larger count is returned. Only whole boxes count, and boxes may not hang
    over the pallet edge.

    Args:
        pallet_l: Pallet length in cm, a positive int.
        pallet_w: Pallet width in cm, a positive int.
        box_l: Box length in cm, a positive int.
        box_w: Box width in cm, a positive int.

    Returns:
        The number of boxes per layer as an int, possibly 0.

    Raises:
        ValueError: If any dimension is not positive.

    >>> boxes_per_layer(120, 80, 40, 30)
    8
    >>> boxes_per_layer(120, 80, 50, 50)
    2
    """
    if min(pallet_l, pallet_w, box_l, box_w) <= 0:
        raise ValueError("dimensions must be positive")
    lengthwise = (pallet_l // box_l) * (pallet_w // box_w)
    turned = (pallet_l // box_w) * (pallet_w // box_l)
    return max(lengthwise, turned)


def layers_allowed(box_h_cm, max_height_cm=None):
    """Return how many layers of boxes may be stacked on a pallet.

    The pallet base is 15 cm high and counts against the height limit. The
    limit defaults to 150 cm and a stack that reaches the limit exactly is
    allowed. Only whole layers count; the answer is 0 when not even one layer
    fits.

    Args:
        box_h_cm: Height of one box layer in cm, a positive int.
        max_height_cm: Height limit in cm including the base. Defaults to 150.

    Returns:
        The number of layers as an int, never negative.

    Raises:
        ValueError: If box_h_cm is not positive.

    >>> layers_allowed(30)
    4
    >>> layers_allowed(40, 100)
    2
    """
    if box_h_cm <= 0:
        raise ValueError("box_h_cm must be positive")
    if max_height_cm is None:
        max_height_cm = 150
    return max(0, (max_height_cm - _BASE_CM) // box_h_cm)


def pallet_load_units(per_layer, layers, weight_limit_kg, box_kg):
    """Return how many boxes can be loaded on a pallet.

    The count is limited by space (boxes per layer times layers) and also by
    weight: the boxes together may not weigh more than the weight limit, so
    the smaller of the two counts is returned. A load that weighs exactly the
    limit is allowed.

    Args:
        per_layer: Boxes per layer, an int not negative.
        layers: Number of layers, an int not negative.
        weight_limit_kg: Pallet weight limit in kg, an int not negative.
        box_kg: Weight of one box in kg, a positive int.

    Returns:
        The number of boxes as an int.

    Raises:
        ValueError: If box_kg is not positive or another value is negative.

    >>> pallet_load_units(12, 5, 1000, 10)
    60
    >>> pallet_load_units(0, 5, 1000, 10)
    0
    """
    if box_kg <= 0:
        raise ValueError("box_kg must be positive")
    if per_layer < 0 or layers < 0 or weight_limit_kg < 0:
        raise ValueError("counts and limits must not be negative")
    by_space = per_layer * layers
    by_weight = weight_limit_kg // box_kg
    return min(by_space, by_weight)


def fill_percent(units, capacity):
    """Return how full a pallet is, as a percentage.

    The value is units divided by capacity times 100, rounded to one decimal
    place with halves rounded up. A full pallet gives 100.0 and an empty one
    gives 0.0.

    Args:
        units: Boxes loaded, an int from 0 to capacity.
        capacity: Boxes that fit, a positive int.

    Returns:
        The fill level as a float with one decimal.

    Raises:
        ValueError: If capacity is not positive, or units is negative or
            larger than capacity.

    >>> fill_percent(45, 60)
    75.0
    >>> fill_percent(1, 3)
    33.3
    """
    if capacity <= 0:
        raise ValueError("capacity must be positive")
    if units < 0 or units > capacity:
        raise ValueError("units must be between 0 and capacity")
    return ((units * 2000 + capacity) // (2 * capacity)) / 10
