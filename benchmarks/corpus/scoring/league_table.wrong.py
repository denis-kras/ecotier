"""League table arithmetic: points, deductions, ordering and relegation.

A table row is a tuple (name, points, goal_difference, goals_for). Team
names are plain strings and are compared exactly as written.
"""


def table_points(wins, draws, win_value=3):
    """Return the league points earned from wins and draws.

    Each win earns win_value points, each draw earns 1 point and each loss
    earns nothing. Losses are therefore not passed in.

    Args:
        wins: Number of wins, an int that is not negative.
        draws: Number of draws, an int that is not negative.
        win_value: Points for a win. Defaults to 3; some older leagues use 2.

    Returns:
        The total points as an int.

    Raises:
        ValueError: If wins or draws is negative.

    >>> table_points(10, 4)
    34
    >>> table_points(10, 4, win_value=2)
    24
    """
    if wins < 0 or draws < 0:
        raise ValueError("wins and draws must not be negative")
    return wins * win_value + draws


def points_after_deduction(points, deduction):
    """Return a team's points after a disciplinary deduction.

    The deduction is subtracted from the points, but a team never drops below
    0 points: if the deduction is larger than the points, the result is 0.
    A deduction of 0 leaves the points unchanged.

    Args:
        points: The points before the deduction, an int that is not negative.
        deduction: The points to remove, an int that is not negative.

    Returns:
        The remaining points as an int, at least 0.

    >>> points_after_deduction(40, 9)
    31
    >>> points_after_deduction(5, 12)
    0
    """
    return max(0, points - deduction)


def standings_order(rows):
    """Return the team names of a table from first place to last place.

    Rows are ordered by points, highest first. Teams level on points are
    ordered by goal difference, highest first, then by goals scored, highest
    first. Teams still level are ordered alphabetically by name, from A to Z.
    The input list is not changed.

    Args:
        rows: A list of tuples (name, points, goal_difference, goals_for).

    Returns:
        A list of the team names in table order.

    >>> standings_order([("Reds", 30, 5, 20), ("Blues", 33, 1, 15)])
    ['Blues', 'Reds']
    >>> standings_order([("Reds", 30, 5, 20), ("Blues", 30, 9, 15)])
    ['Blues', 'Reds']
    """
    ordered = sorted(rows, key=lambda row: row[0], reverse=True)
    ordered.sort(key=lambda row: (-row[1], -row[2], -row[3]))
    return [row[0] for row in ordered]


def in_relegation_zone(position, teams, spots=3):
    """Tell whether a table position is in the relegation zone.

    The last spots places of the table are relegated. Position 1 is the top
    of the table and position teams is the bottom, so a team is relegated
    when its position is greater than teams - spots.

    Args:
        position: The place in the table, an int from 1 to teams.
        teams: The number of teams in the league, a positive int.
        spots: The number of relegation places. Defaults to 3.

    Returns:
        True when the position is in the relegation zone, else False.

    Raises:
        ValueError: If position is outside 1 to teams.

    >>> in_relegation_zone(18, 20)
    True
    >>> in_relegation_zone(5, 20)
    False
    """
    if not 1 <= position <= teams:
        raise ValueError("position must be between 1 and teams")
    return position > teams - spots
