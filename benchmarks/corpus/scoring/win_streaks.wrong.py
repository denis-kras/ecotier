"""Streak statistics from a team's results.

Results are written as a string with one letter per game, oldest game
first: "W" for a win, "D" for a draw and "L" for a loss. An empty string
means that no games have been played yet.
"""


def _check(results):
    """Raise ValueError when the results contain a letter other than W, D, L."""
    for letter in results:
        if letter not in "WDL":
            raise ValueError("unknown result letter: " + repr(letter))


def current_streak(results):
    """Return the letter and length of the run that ends the results.

    The run is the longest block of identical letters at the end of the
    string, so "WWDDD" has the current streak of three draws. For an empty
    string the answer is the empty letter and length 0.

    Args:
        results: A string of the letters W, D and L, oldest game first.

    Returns:
        A tuple (letter, length) with the letter as a one character string.

    Raises:
        ValueError: If the string contains any other letter.

    >>> current_streak("LWWW")
    ('W', 3)
    >>> current_streak("")
    ('', 0)
    """
    _check(results)
    if not results:
        return ("", 0)
    last = results[-1]
    length = 0
    for letter in reversed(results):
        if letter != last:
            break
        length += 1
    return (last, length)


def longest_win_streak(results):
    """Return the largest number of wins in a row anywhere in the results.

    Only the letter W extends a run. A draw or a loss ends the run, so "WWDWW"
    has a longest win streak of 2. The result is 0 when there are no wins;
    any letter other than W, D and L raises ValueError.

    Args:
        results: A string of the letters W, D and L, oldest game first.

    Returns:
        The length of the longest run of wins as an int.

    >>> longest_win_streak("WWLWWW")
    3
    >>> longest_win_streak("DLD")
    0
    """
    _check(results)
    best = 0
    run = 0
    for letter in results:
        run = run + 1 if letter == "W" else 0
        best = max(best, run)
    return best


def unbeaten_run(results):
    """Return the number of games since the last loss.

    Counting back from the most recent game, both wins and draws continue the
    run and the count stops at the first loss. If the team has never lost,
    every game counts. The result is 0 when the latest game was a loss or
    when there are no games; an unknown letter raises ValueError.

    Args:
        results: A string of the letters W, D and L, oldest game first.

    Returns:
        The number of unbeaten games as an int.

    >>> unbeaten_run("LWDW")
    3
    >>> unbeaten_run("WDL")
    0
    """
    _check(results)
    count = 0
    for letter in reversed(results):
        if letter == "L":
            break
        count += 1
    return count


def streak_bonus(length, step=10, cap=50):
    """Return the bonus points for a winning streak.

    There is no bonus for a streak of 1 or 2 wins. From the third win on, the
    bonus grows by step points for every win after the second, so a streak of
    3 earns step points and a streak of 4 earns 2 * step. The bonus never
    exceeds cap.

    Args:
        length: The length of the winning streak, an int that is not
            negative.
        step: The points added for each win after the second. Defaults to 10.
        cap: The largest bonus that can be paid. Defaults to 50.

    Returns:
        The bonus as an int.

    >>> streak_bonus(2)
    0
    >>> streak_bonus(9, 10, 50)
    50
    """
    if length < 3:
        return 0
    return min(cap, step * (length - 1))
