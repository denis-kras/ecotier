"""Pallet building: boxes per layer, layers per stack, weight and pallet count.

Lengths are in centimetres, weights in kilograms. A pallet is loaded with
identical boxes that are laid flat and stacked in complete layers.
"""

import math


def boxes_per_layer(pallet_len, pallet_wid, box_len, box_wid):
    """Return the most boxes that fit in one layer of a pallet.

    The boxes are laid in a plain grid. Both ways of turning the box are tried,
    the box length along the pallet length and the box length along the pallet
    width, and the larger count is returned. Boxes may not overhang the pallet.

    Args:
        pallet_len: Pallet length in cm, a positive int.
        pallet_wid: Pallet width in cm, a positive int.
        box_len: Box length in cm, a positive int.
        box_wid: Box width in cm, a positive int.

    Returns:
        The number of boxes in a layer as an int, 0 when no box fits.

    >>> boxes_per_layer(120, 80, 40, 30)
    8
    >>> boxes_per_layer(120, 100, 50, 30)
    8
    """
    straight = (pallet_len // box_len) * (pallet_wid // box_wid)
    turned = (pallet_len // box_wid) * (pallet_wid // box_len)
    return max(straight, turned)


def layers_that_fit(max_height_cm, box_height_cm, base_cm=None):
    """Return how many full layers can be stacked on a pallet.

    The height limit applies to the whole load including the pallet itself, so
    the height of the empty pallet base is deducted from max_height_cm before
    the layers are counted. The base is 15 cm unless base_cm is given. Only
    complete layers count, and the result is 0 when not even one layer fits.

    Args:
        max_height_cm: Height limit of the load in cm, a number.
        box_height_cm: Height of one layer in cm, a positive number.
        base_cm: Height of the empty pallet in cm, or None for 15.

    Returns:
        The number of layers as an int that is not negative.

    Raises:
        ValueError: If box_height_cm is not positive.

    >>> layers_that_fit(120, 20, 0)
    6
    >>> layers_that_fit(10, 20, 0)
    0
    """
    if box_height_cm <= 0:
        raise ValueError("box_height_cm must be positive")
    if base_cm is None:
        base_cm = 15
    room = max_height_cm - base_cm
    if room < box_height_cm:
        return 0
    return int(room // box_height_cm)


def pallet_weight(layers, per_layer, box_kg, pallet_kg=20.0):
    """Return the gross weight of a loaded pallet.

    The weight is the number of boxes (layers times boxes per layer) times the
    weight of one box, plus the weight of the empty pallet. The result is
    rounded to 1 decimal.

    Args:
        layers: Number of layers, an int that is not negative.
        per_layer: Boxes in each layer, an int that is not negative.
        box_kg: Weight of one box in kg, a number that is not negative.
        pallet_kg: Weight of the empty pallet in kg. Defaults to 20.0.

    Returns:
        The gross weight in kg as a float.

    >>> pallet_weight(5, 8, 12.5)
    520.0
    >>> pallet_weight(0, 8, 12.5, 18.5)
    18.5
    """
    return round(layers * per_layer * box_kg + pallet_kg, 1)


def pallets_needed(total_boxes, boxes_per_pallet):
    """Return how many pallets are needed to ship a number of boxes.

    Each pallet takes boxes_per_pallet boxes and the last pallet may be only
    partly filled. Zero boxes need zero pallets.

    Args:
        total_boxes: Boxes to ship, an int that is not negative.
        boxes_per_pallet: Boxes on a full pallet, an int of at least 1.

    Returns:
        The number of pallets as an int.

    Raises:
        ValueError: If total_boxes is negative or boxes_per_pallet is below 1.

    >>> pallets_needed(100, 40)
    3
    >>> pallets_needed(80, 40)
    2
    """
    if total_boxes < 0 or boxes_per_pallet < 1:
        raise ValueError("total_boxes must not be negative, boxes_per_pallet at least 1")
    return math.ceil(total_boxes / boxes_per_pallet)
