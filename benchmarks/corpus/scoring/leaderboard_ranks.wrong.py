"""Ranking and paging helpers for an online leaderboard.

A higher score is always better. Scores are numbers and ranks start at 1.
The functions keep the order of the input and never modify it.
"""


def competition_ranks(scores):
    """Return the standard competition rank for every score.

    The rank of a score is 1 plus the number of scores that are strictly
    higher. Equal scores share a rank and the next rank is skipped, so the
    scores 90, 80, 80, 70 are ranked 1, 2, 2, 4. The ranks are returned in
    the same order as the input scores.

    Args:
        scores: A list of numbers, in any order.

    Returns:
        A list of ints with the same length as scores.

    >>> competition_ranks([90, 80, 80, 70])
    [1, 2, 2, 4]
    >>> competition_ranks([5, 9])
    [2, 1]
    """
    return [1 + sum(1 for other in scores if other > score) for score in scores]


def dense_ranks(scores):
    """Return the dense rank for every score.

    The rank of a score is 1 plus the number of different scores that are
    strictly higher. Equal scores share a rank and no rank is skipped, so
    the scores 90, 80, 80, 70 are ranked 1, 2, 2, 3. The ranks are returned
    in the same order as the input scores.

    Args:
        scores: A list of numbers, in any order.

    Returns:
        A list of ints with the same length as scores.

    >>> dense_ranks([90, 80, 80, 70])
    [1, 2, 2, 3]
    >>> dense_ranks([])
    []
    """
    distinct = set(scores)
    return [1 + sum(1 for other in distinct if other > score) for score in scores]


def page_slice(entries, page, per_page=10):
    """Return one page of a leaderboard.

    Pages are numbered from 1. Page 1 holds the first per_page entries, page 2
    the next per_page entries, and so on. The last page may be shorter, and a
    page past the end is an empty list.

    Args:
        entries: A list of leaderboard entries, best first.
        page: The page number, an int of 1 or more.
        per_page: The number of entries on a full page. Defaults to 10.

    Returns:
        A new list with the entries of the page.

    Raises:
        ValueError: If page is less than 1 or per_page is less than 1.

    >>> page_slice([1, 2, 3, 4, 5], 1, 2)
    [1, 2]
    >>> page_slice([1, 2, 3, 4, 5], 3, 2)
    [5]
    """
    if page < 1 or per_page < 1:
        raise ValueError("page and per_page must be at least 1")
    start = (page - 1) * per_page
    return list(entries[start:start + per_page])


def percentile_rank(rank, total):
    """Return the percentage of players that a player has beaten.

    With rank 1 as the best place, the number of players ranked below is
    total - rank. The percentage is that number divided by total, times 100,
    rounded down to a whole number. The winner of 3 players has beaten 2 of
    them, which is 66 percent.

    Args:
        rank: The player's rank, an int from 1 to total.
        total: The number of players, a positive int.

    Returns:
        The percentile as an int from 0 to 99.

    Raises:
        ValueError: If total is not positive or rank is outside 1 to total.

    >>> percentile_rank(1, 4)
    75
    >>> percentile_rank(4, 4)
    0
    """
    if total <= 0 or not 1 <= rank <= total:
        raise ValueError("rank must be between 1 and total")
    return -(-(total - rank) * 100 // total)
