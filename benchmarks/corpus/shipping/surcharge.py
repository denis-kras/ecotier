"""Carrier surcharges in cents: fuel, residential, peak season and totals."""


def fuel_surcharge_cents(base_cents, fuel_index):
    """Return the fuel surcharge for a base charge.

    The surcharge percentage is 0 while the fuel index is 100 or lower. Above
    100 it grows by 1 percent for every full 10 index points over 100, and it
    is capped at 25 percent however high the index goes. The surcharge is
    rounded half up to a whole cent.

    Args:
        base_cents: The base charge in cents, an int not negative.
        fuel_index: The published fuel index, a number.

    Returns:
        The surcharge in cents as an int.

    Raises:
        ValueError: If base_cents is negative.

    >>> fuel_surcharge_cents(1000, 130)
    30
    >>> fuel_surcharge_cents(1000, 100)
    0
    """
    if base_cents < 0:
        raise ValueError("base_cents must not be negative")
    percent = 0 if fuel_index <= 100 else int((fuel_index - 100) // 10)
    percent = min(percent, 25)
    return (base_cents * percent + 50) // 100


def residential_surcharge_cents(is_residential, weight_kg):
    """Return the surcharge for delivery to a home address.

    A business address pays nothing. A residential address pays 400 cents, and
    a parcel that weighs more than 30 kg (30 kg itself is not more) pays 100
    cents extra for the heavy delivery.

    Args:
        is_residential: True for a home address.
        weight_kg: The parcel weight in kg, a number not negative.

    Returns:
        The surcharge in cents as an int.

    Raises:
        ValueError: If weight_kg is negative.

    >>> residential_surcharge_cents(True, 5)
    400
    >>> residential_surcharge_cents(False, 50)
    0
    """
    if weight_kg < 0:
        raise ValueError("weight_kg must not be negative")
    if not is_residential:
        return 0
    return 400 + (100 if weight_kg > 30 else 0)


def peak_season_cents(day_of_year, base_cents):
    """Return the peak season surcharge for a ship date.

    Days 305 to 360 of the year, both included, are peak days and carry 12
    percent of the base charge, rounded down to a whole cent. All other days
    carry no surcharge.

    Args:
        day_of_year: The ship date as a day number, an int from 1 to 366.
        base_cents: The base charge in cents, an int not negative.

    Returns:
        The surcharge in cents as an int.

    Raises:
        ValueError: If the day is outside 1 to 366 or base_cents is negative.

    >>> peak_season_cents(310, 1000)
    120
    >>> peak_season_cents(100, 1000)
    0
    """
    if not 1 <= day_of_year <= 366:
        raise ValueError("day_of_year must be 1 to 366")
    if base_cents < 0:
        raise ValueError("base_cents must not be negative")
    if 305 <= day_of_year <= 360:
        return base_cents * 12 // 100
    return 0


def sum_surcharges_cents(amounts):
    """Add up a list of surcharge amounts.

    Entries that are None stand for a surcharge that does not apply and are
    skipped. An empty list adds up to 0. Every other entry must be an int that
    is not negative.

    Args:
        amounts: A list of ints in cents or None.

    Returns:
        The sum in cents as an int.

    Raises:
        ValueError: If an entry is negative.

    >>> sum_surcharges_cents([400, None, 120])
    520
    >>> sum_surcharges_cents([])
    0
    """
    total = 0
    for amount in amounts:
        if amount is None:
            continue
        if amount < 0:
            raise ValueError("amounts must not be negative")
        total += amount
    return total
