"""Single elimination bracket planning for tournaments with seeded players.

Seed 1 is the strongest entrant. Brackets always have a power of two number
of slots, and empty slots become byes that are given to the best seeds.
"""


def bracket_size(entrants):
    """Return the number of slots in the smallest bracket that fits everyone.

    The size is the smallest power of two that is greater than or equal to the
    number of entrants, and it is at least 2. A field that already is a power
    of two needs no extra slots.

    Args:
        entrants: The number of entrants, an int of 2 or more.

    Returns:
        The bracket size as an int: 2, 4, 8, 16 and so on.

    Raises:
        ValueError: If entrants is less than 2.

    >>> bracket_size(9)
    16
    >>> bracket_size(8)
    8
    """
    if entrants < 2:
        raise ValueError("a bracket needs at least 2 entrants")
    size = 2
    while size < entrants:
        size *= 2
    return size


def bye_count(entrants, size=None):
    """Return the number of byes in a bracket.

    A bye is a slot with no opponent. It equals the bracket size minus the
    number of entrants. When size is not given it defaults to the smallest
    power of two that fits all entrants, so a field of exactly 8 gets no byes.

    Args:
        entrants: The number of entrants, an int of 2 or more.
        size: The bracket size, a power of two that is not smaller than
            entrants. Defaults to the smallest bracket that fits everyone.

    Returns:
        The number of byes as an int, 0 or more.

    Raises:
        ValueError: If entrants is less than 2.

    >>> bye_count(5)
    3
    >>> bye_count(6)
    2
    """
    if entrants < 2:
        raise ValueError("a bracket needs at least 2 entrants")
    if size is None:
        size = 1 << entrants.bit_length()
    return size - entrants


def first_round_pairs(size):
    """Return the first round pairings of a standard seeded bracket.

    Seed i meets seed size + 1 - i for i from 1 up to size / 2, so the best
    seed plays the worst and the pairs are listed in order of the better
    seed. Each pair is a tuple with the better seed first.

    Args:
        size: The bracket size, a power of two that is at least 2.

    Returns:
        A list of size / 2 tuples (better_seed, worse_seed).

    Raises:
        ValueError: If size is not a power of two of at least 2.

    >>> first_round_pairs(4)
    [(1, 4), (2, 3)]
    >>> first_round_pairs(2)
    [(1, 2)]
    """
    if size < 2 or size & (size - 1) != 0:
        raise ValueError("size must be a power of two, at least 2")
    return [(seed, size + 1 - seed) for seed in range(1, size // 2 + 1)]


def round_count(entrants):
    """Return how many rounds a single elimination event needs.

    The count is the base 2 logarithm of the bracket size, which means the
    logarithm of the entrants rounded up to a whole number. Two entrants need
    1 round, and 5 to 8 entrants need 3 rounds.

    Args:
        entrants: The number of entrants, an int of 2 or more.

    Returns:
        The number of rounds as an int, at least 1.

    Raises:
        ValueError: If entrants is less than 2.

    >>> round_count(8)
    3
    >>> round_count(5)
    3
    """
    return bracket_size(entrants).bit_length() - 1
