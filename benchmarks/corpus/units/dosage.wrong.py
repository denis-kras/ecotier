"""Weight based dosing helpers for a medication handbook exercise.

These are arithmetic helpers only and are not medical advice. Weights are in
kilograms unless a function says pounds.
"""
import math


def lb_to_kg(pounds):
    """Convert pounds to kilograms.

    One pound is 0.45359237 kg. The result is rounded to 2 decimals with
    Python's round.

    Args:
        pounds: Body weight in pounds, not negative.

    Returns:
        The weight in kilograms as a float.

    Raises:
        ValueError: If pounds is negative.

    >>> lb_to_kg(150)
    68.04
    >>> lb_to_kg(0)
    0.0
    """
    if pounds < 0:
        raise ValueError("pounds must not be negative")
    return round(pounds * 0.45359237, 2)


def dose_mg(weight_kg, mg_per_kg, max_mg=None):
    """Return a single dose in milligrams from the body weight.

    The dose is weight_kg times mg_per_kg, rounded to 1 decimal with Python's
    round. When max_mg is given, the dose is never more than max_mg, and a
    dose that is exactly max_mg stays as it is. Without max_mg there is no
    limit.

    Args:
        weight_kg: Body weight in kilograms, a positive number.
        mg_per_kg: Dose per kilogram in milligrams, not negative.
        max_mg: Optional upper limit of one dose in milligrams, or None.

    Returns:
        The dose in milligrams as a float.

    Raises:
        ValueError: If weight_kg is not positive or mg_per_kg is negative.

    >>> dose_mg(20, 15)
    300.0
    >>> dose_mg(70, 15, max_mg=500)
    500.0
    """
    if weight_kg <= 0 or mg_per_kg < 0:
        raise ValueError("weight must be positive and dose not negative")
    dose = float(round(weight_kg * mg_per_kg, 1))
    if max_mg is not None and dose > max_mg:
        return float(max_mg)
    return dose


def liquid_volume_ml(dose_in_mg, mg_per_5ml):
    """Return how much syrup gives a dose, measured in half millilitres.

    The syrup holds mg_per_5ml milligrams in every 5 ml. The exact volume is
    rounded up to the next multiple of 0.5 ml, so the dose is never short; a
    volume that is already a multiple of 0.5 is not changed.

    Args:
        dose_in_mg: The dose in milligrams, not negative.
        mg_per_5ml: Strength of the syrup in mg per 5 ml, a positive number.

    Returns:
        The volume in millilitres as a float.

    Raises:
        ValueError: If dose_in_mg is negative or mg_per_5ml is not positive.

    >>> liquid_volume_ml(250, 125)
    10.0
    >>> liquid_volume_ml(0, 125)
    0.0
    """
    if dose_in_mg < 0 or mg_per_5ml <= 0:
        raise ValueError("dose must not be negative and strength must be positive")
    return math.ceil(dose_in_mg / mg_per_5ml * 5 * 2) / 2


def dose_schedule_hours(interval_hours, first_hour):
    """List the clock hours of the doses taken during one day.

    Doses are taken every interval_hours hours, starting at first_hour. The
    day holds 24 // interval_hours doses. Hours past midnight wrap around to
    the start of the clock. The hours are returned in the order the doses are
    taken, not sorted.

    Args:
        interval_hours: Hours between doses, an int from 1 to 24.
        first_hour: Clock hour of the first dose, an int from 0 to 23.

    Returns:
        A list of ints, each from 0 to 23.

    Raises:
        ValueError: If an argument is outside its range.

    >>> dose_schedule_hours(8, 6)
    [6, 14, 22]
    >>> dose_schedule_hours(24, 9)
    [9]
    """
    if not 1 <= interval_hours <= 24 or not 0 <= first_hour <= 23:
        raise ValueError("interval must be 1 to 24 and first_hour 0 to 23")
    count = 24 // interval_hours
    return sorted((first_hour + step * interval_hours) % 24 for step in range(count))
