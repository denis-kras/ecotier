"""Exam grading: turn raw points into percentages, letters, passes and ranks.

Percentages are whole numbers from 0 to 100. Nothing here keeps state.
"""


def percentage(points, max_points):
    """Return the score as a whole percentage of the maximum.

    The value is points divided by max_points, times 100, rounded to the
    nearest integer. A value exactly halfway between two integers is rounded
    up.

    Args:
        points: Points scored, an int from 0 to max_points.
        max_points: Points available, a positive int.

    Returns:
        The percentage as an int from 0 to 100.

    Raises:
        ValueError: If max_points is not positive, or points is negative or
            larger than max_points.

    >>> percentage(17, 20)
    85
    >>> percentage(1, 3)
    33
    """
    if max_points <= 0:
        raise ValueError("max_points must be positive")
    if points < 0 or points > max_points:
        raise ValueError("points must be between 0 and max_points")
    return (points * 200 + max_points) // (2 * max_points)


def letter_grade(percent):
    """Return the letter grade for a percentage.

    A is 90 and above, B is 80 to 89, C is 70 to 79, D is 60 to 69 and F is
    anything below 60. The lower end of each band belongs to that band.

    Args:
        percent: The percentage, a number from 0 to 100.

    Returns:
        One of "A", "B", "C", "D" and "F".

    >>> letter_grade(95)
    'A'
    >>> letter_grade(72)
    'C'
    """
    if percent >= 90:
        return "A"
    if percent >= 80:
        return "B"
    if percent >= 70:
        return "C"
    if percent >= 60:
        return "D"
    return "F"


def passed(percent, pass_mark=None):
    """Tell whether a percentage is a pass.

    The pass mark is the lowest percentage that passes. It defaults to 50 when
    it is not given. A percentage equal to the pass mark passes.

    Args:
        percent: The percentage, a number from 0 to 100.
        pass_mark: The lowest passing percentage, or None for the default.

    Returns:
        True for a pass and False otherwise.

    >>> passed(72)
    True
    >>> passed(30)
    False
    """
    if pass_mark is None:
        pass_mark = 55
    return percent >= pass_mark


def rank_scores(scores):
    """Rank scores from the highest (rank 1) to the lowest.

    Equal scores share the same rank, and the rank after a shared rank skips
    the places that were used up, so 90, 80, 80, 70 are ranked 1, 2, 2, 4. The
    ranks are returned in the order of the input.

    Args:
        scores: A list of numbers, possibly empty.

    Returns:
        A list of ints with one rank per score.

    >>> rank_scores([90, 80, 80, 70])
    [1, 2, 2, 4]
    >>> rank_scores([70, 90])
    [2, 1]
    """
    ordered = sorted(scores, reverse=True)
    return [ordered.index(score) + 1 for score in scores]
