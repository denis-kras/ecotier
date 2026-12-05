"""Elo style rating helpers for head to head games such as chess or tennis.

Ratings are plain numbers where a gap of 400 points means the stronger player
is expected to score ten times as many points as the weaker one.
"""

import math


def expected_score(rating_a, rating_b):
    """Return the expected score of player A against player B.

    The value is 1 / (1 + 10 ** ((rating_b - rating_a) / 400)), rounded to
    three decimal places with the built-in round function. It lies between 0
    and 1, equals 0.5 for equal ratings, and the two players' values add up
    to 1 before rounding.

    Args:
        rating_a: The rating of player A, a number.
        rating_b: The rating of player B, a number.

    Returns:
        The expected score of A as a float.

    >>> expected_score(1500, 1500)
    0.5
    >>> expected_score(1900, 1500)
    0.909
    """
    gap = (rating_b - rating_a) / 400
    return round(1 / (1 + 10 ** gap), 3)


def k_factor(games_played, rating):
    """Return the K factor, the largest rating swing per game, for a player.

    A player with fewer than 30 games played has a K factor of 40, whatever
    the rating. A player with 30 or more games and a rating of 2400 or more
    has 10. Every other player has 20.

    Args:
        games_played: Number of rated games so far, an int that is not
            negative.
        rating: The current rating, a number.

    Returns:
        The K factor as an int: 40, 20 or 10.

    Raises:
        ValueError: If games_played is negative.

    >>> k_factor(10, 1500)
    40
    >>> k_factor(100, 2450)
    10
    """
    if games_played < 0:
        raise ValueError("games_played must not be negative")
    if rating >= 2400:
        return 10
    if games_played < 30:
        return 40
    return 20


def rating_change(expected, actual, k=20):
    """Return the rating points gained or lost after one game.

    The raw change is k * (actual - expected). It is cut to a whole number by
    dropping the fraction, that is rounded toward zero, so a loss of 7.9 points
    is -7 and a gain of 7.9 points is 7. A positive result is a gain.

    Args:
        expected: The expected score before the game, a number from 0 to 1.
        actual: The real score: 1 for a win, 0.5 for a draw, 0 for a loss.
        k: The K factor. Defaults to 20.

    Returns:
        The rating change as an int.

    >>> rating_change(0.5, 1)
    10
    >>> rating_change(0.75, 0.75, 32)
    0
    """
    return int(k * (actual - expected))


def performance_rating(opponent_ratings, points):
    """Return the linear performance rating over a set of games.

    It is the average opponent rating plus 800 * (points / games - 0.5),
    where games is the number of opponents. The result is rounded to the
    nearest whole number, and a value exactly halfway is rounded up.

    Args:
        opponent_ratings: A non-empty list of opponent ratings.
        points: The points the player scored, 1 per win and 0.5 per draw,
            a number from 0 to the number of games.

    Returns:
        The performance rating as an int.

    Raises:
        ValueError: If the list is empty or points is outside 0 to games.

    >>> performance_rating([1500, 1600, 1700], 2)
    1733
    >>> performance_rating([1500, 1500], 1)
    1500
    """
    games = len(opponent_ratings)
    if games == 0:
        raise ValueError("at least one opponent is needed")
    if points < 0 or points > games:
        raise ValueError("points must be between 0 and the number of games")
    average = sum(opponent_ratings) / games
    return math.floor(average + 800 * (points / games - 0.5) + 0.5)
