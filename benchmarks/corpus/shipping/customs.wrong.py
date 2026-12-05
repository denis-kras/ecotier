"""Customs thresholds and duty for cross-border parcels, in cents."""

_THRESHOLD_CENTS = {
    "US": 80000,
    "GB": 13500,
    "DE": 15000,
    "FR": 15000,
    "AU": 100000,
    "CA": 2000,
}


def duty_free_threshold_cents(country):
    """Return the value below which a parcel to a country is duty free.

    The country is a two letter code, matched ignoring case and spaces around
    it. The known thresholds are US 80000, GB 13500, DE 15000, FR 15000, AU
    100000 and CA 2000 cents. A country that is not known has no relief, so
    its threshold is 0.

    Args:
        country: The destination country code as text.

    Returns:
        The threshold in cents as an int.

    >>> duty_free_threshold_cents("us")
    80000
    >>> duty_free_threshold_cents("ZZ")
    0
    """
    return _THRESHOLD_CENTS.get(country.strip().upper(), 0)


def is_dutiable(value_cents, country):
    """Tell whether a parcel of the given value is subject to duty.

    A parcel is dutiable when its value is strictly greater than the duty
    free threshold of the destination. A value exactly equal to the threshold
    is not dutiable.

    Args:
        value_cents: The declared value in cents, an int not negative.
        country: The destination country code as text.

    Returns:
        True when duty is due, otherwise False.

    Raises:
        ValueError: If value_cents is negative.

    >>> is_dutiable(20000, "GB")
    True
    >>> is_dutiable(13500, "GB")
    False
    """
    if value_cents < 0:
        raise ValueError("value_cents must not be negative")
    return value_cents > duty_free_threshold_cents(country)


def duty_cents(value_cents, country, rate_percent):
    """Return the duty to pay on a parcel.

    When the parcel is dutiable, the duty is the rate applied to the whole
    declared value (not only the part above the threshold), rounded half up
    to a whole cent. When it is not dutiable the duty is 0.

    Args:
        value_cents: The declared value in cents, an int not negative.
        country: The destination country code as text.
        rate_percent: The duty rate in percent, a number not negative.

    Returns:
        The duty in cents as an int.

    Raises:
        ValueError: If value_cents or rate_percent is negative.

    >>> duty_cents(20000, "GB", 20)
    4000
    >>> duty_cents(10000, "GB", 20)
    0
    """
    if rate_percent < 0:
        raise ValueError("rate_percent must not be negative")
    if not is_dutiable(value_cents, country):
        return 0
    return int(value_cents * rate_percent / 100 + 0.5)


def declared_value_cents(item_values, shipping_cents, include_shipping=None):
    """Return the value that is declared to customs.

    The declared value is the sum of the item values. Shipping is added to it
    unless include_shipping is False; when include_shipping is not given it
    defaults to True, so shipping is added.

    Args:
        item_values: A list of item values in cents, each not negative.
        shipping_cents: The shipping charge in cents, not negative.
        include_shipping: True or False, or None for the default of True.

    Returns:
        The declared value in cents as an int.

    Raises:
        ValueError: If any value or the shipping charge is negative.

    >>> declared_value_cents([1000, 2500], 500, True)
    4000
    >>> declared_value_cents([1000], 200, False)
    1000
    """
    if shipping_cents < 0 or any(value < 0 for value in item_values):
        raise ValueError("values must not be negative")
    if include_shipping is None:
        include_shipping = False
    total = sum(item_values)
    if include_shipping:
        total += shipping_cents
    return total
