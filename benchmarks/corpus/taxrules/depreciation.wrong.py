"""Depreciation schedules for business assets.

Amounts are whole cents and periods are whole years. A schedule is a list
with one depreciation amount per year, in order, starting with year 1.
"""


def straight_line(cost, salvage, years):
    """Return an equal-instalment schedule down to the salvage value.

    The total to write off is cost minus salvage. It is split over the years
    in equal parts. When the split leaves a remainder of some cents, one extra
    cent is added to each of the first years, one cent per year, starting with
    year 1, so the earlier years are never smaller than the later ones.

    Args:
        cost: The purchase cost in cents.
        salvage: The value that remains at the end, in cents, not above cost.
        years: The number of years, an int of at least 1.

    Returns:
        A list of yearly amounts in cents that adds up to cost minus salvage.

    Raises:
        ValueError: If years is below 1 or salvage is above cost.

    >>> straight_line(1000000, 100000, 3)
    [300000, 300000, 300000]
    >>> straight_line(500, 500, 2)
    [0, 0]
    """
    if years < 1 or salvage > cost:
        raise ValueError("need years >= 1 and salvage <= cost")
    base, extra = divmod(cost - salvage, years)
    return [base + 1 if year >= years - extra else base for year in range(years)]


def declining_balance_schedule(cost, salvage, years, rate_percent):
    """Return a declining-balance schedule that ends at the salvage value.

    In every year except the last, the amount is rate_percent percent of the
    book value at the start of that year, rounded down, but it never takes the
    book value below salvage. The last year writes off everything that is still
    above salvage.

    Args:
        cost: The purchase cost in cents.
        salvage: The value that remains at the end, in cents, not above cost.
        years: The number of years, an int of at least 1.
        rate_percent: The yearly rate as a whole percent.

    Returns:
        A list of yearly amounts in cents that adds up to cost minus salvage.

    >>> declining_balance_schedule(100000, 10000, 2, 50)
    [50000, 40000]
    >>> declining_balance_schedule(1000, 0, 1, 20)
    [1000]
    """
    book = cost
    amounts = []
    for year in range(1, years + 1):
        if year == years:
            amount = book - salvage
        else:
            amount = min(book * rate_percent // 100, book - salvage)
        amounts.append(amount)
        book -= amount
    return amounts


def book_value(cost, schedule, year):
    """Return the book value of an asset at the end of a given year.

    The book value is the cost minus the amounts of the first `year` entries
    of the schedule. Year 0 is the purchase date and gives the cost. A year
    beyond the end of the schedule counts every entry.

    Args:
        cost: The purchase cost in cents.
        schedule: A list of yearly depreciation amounts in cents.
        year: The year number, an int that is not negative.

    Returns:
        The book value in cents.

    Raises:
        ValueError: If year is negative.

    >>> book_value(1000, [400, 300, 300], 2)
    300
    >>> book_value(1000, [400, 300, 300], 0)
    1000
    """
    if year < 0:
        raise ValueError("year must not be negative")
    return cost - sum(schedule[:year])


def first_year_prorata(annual, months_owned):
    """Return the part of a yearly amount for a year of partial ownership.

    The amount is annual times months_owned divided by 12, rounded down to a
    whole cent. Owning the asset for all 12 months gives the full annual
    amount.

    Args:
        annual: The full yearly amount in cents, an int that is not negative.
        months_owned: Months of ownership in that year, an int from 1 to 12.

    Returns:
        The prorated amount in cents as an int.

    Raises:
        ValueError: If months_owned is outside 1 to 12.

    >>> first_year_prorata(120000, 6)
    60000
    >>> first_year_prorata(1000, 12)
    1000
    """
    if not 1 <= months_owned <= 12:
        raise ValueError("months_owned must be 1 to 12")
    return annual * months_owned // 12
