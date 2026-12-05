"""Ten-pin bowling frame scoring from individual rolls.

Pins are whole numbers from 0 to 10. A game has ten frames. The functions
here look at one frame at a time and never keep state between calls.
"""

MAX_PINS = 10


def classify_frame(first, second=0):
    """Classify a frame from the pins knocked down by its first two rolls.

    A frame is a "strike" when the first roll knocks down all 10 pins; the
    second roll is then ignored. Otherwise it is a "spare" when the two rolls
    together knock down exactly 10 pins, and an "open" frame in all other
    cases.

    Args:
        first: Pins knocked down by the first roll, an int from 0 to 10.
        second: Pins knocked down by the second roll, an int from 0 to 10.
            Defaults to 0.

    Returns:
        One of the strings "strike", "spare" and "open".

    Raises:
        ValueError: If a roll is outside 0 to 10, or if first is below 10 and
            first + second is more than 10.

    >>> classify_frame(10)
    'strike'
    >>> classify_frame(7, 3)
    'spare'
    """
    if not 0 <= first <= MAX_PINS or not 0 <= second <= MAX_PINS:
        raise ValueError("a roll must knock down 0 to 10 pins")
    if first == MAX_PINS:
        return "strike"
    if first + second > MAX_PINS:
        raise ValueError("a frame cannot knock down more than 10 pins")
    if first + second == MAX_PINS:
        return "spare"
    return "open"


def score_frame(first, second, next_rolls):
    """Return the score of one frame including its bonus.

    An open frame scores the pins of its two rolls. A spare scores 10 plus the
    first of the next two rolls. A strike scores 10 plus both of the next two
    rolls. The next rolls are the rolls thrown after this frame, in order.

    Args:
        first: Pins knocked down by the first roll, an int from 0 to 10.
        second: Pins knocked down by the second roll, an int from 0 to 10.
            It is ignored after a strike.
        next_rolls: A list of the pins of the rolls that follow this frame.
            Missing rolls count as 0 pins.

    Returns:
        The frame score as an int from 0 to 30.

    >>> score_frame(10, 0, [10, 7])
    27
    >>> score_frame(4, 5, [10, 10])
    9
    """
    kind = classify_frame(first, second)
    padded = list(next_rolls) + [0, 0]
    if kind == "strike":
        return MAX_PINS + padded[0] + padded[1]
    if kind == "spare":
        return MAX_PINS + padded[0]
    return first + second


def tenth_frame_rolls(first, second):
    """Return how many rolls the player gets in the tenth frame.

    The tenth frame gives 3 rolls when the first roll is a strike or when the
    first two rolls make a spare. Otherwise the frame has 2 rolls. After a
    strike on the first roll the second roll may knock down up to 10 pins
    again, so the pair is only checked for a spare when the first roll is not
    a strike.

    Args:
        first: Pins knocked down by the first roll, an int from 0 to 10.
        second: Pins knocked down by the second roll, an int from 0 to 10.

    Returns:
        The number of rolls in the frame, 2 or 3.

    >>> tenth_frame_rolls(10, 4)
    3
    >>> tenth_frame_rolls(3, 4)
    2
    """
    if not 0 <= first <= MAX_PINS or not 0 <= second <= MAX_PINS:
        raise ValueError("a roll must knock down 0 to 10 pins")
    if first == MAX_PINS:
        return 3
    if first + second == MAX_PINS:
        return 3
    return 2


def running_total(frame_scores):
    """Return the cumulative game total after each frame.

    Entry i of the result is the sum of the first i + 1 frame scores. The
    result has the same length as the input and an empty input gives an empty
    list.

    Args:
        frame_scores: A list of per-frame scores, each an int.

    Returns:
        A list of ints with the running totals.

    >>> running_total([9, 20, 7])
    [9, 29, 36]
    >>> running_total([])
    []
    """
    totals = []
    sum_so_far = 0
    for score in frame_scores:
        sum_so_far += score
        totals.append(sum_so_far)
    return totals
