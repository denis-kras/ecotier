"""VAT on invoices: net and gross conversion and the reverse charge.

Money is in whole cents and VAT rates are whole percents. Countries are
two-letter codes. Only the codes in TRADE_BLOC take part in the reverse
charge between countries.
"""

TRADE_BLOC = frozenset({"AA", "BB", "CC", "DD", "EE"})


def vat_on_net(net, rate):
    """Return the VAT charged on a net amount.

    The VAT is the net amount times the rate divided by 100, rounded half up
    to a whole cent. A rate of 0 gives 0 VAT.

    Args:
        net: The net amount in cents, an int that is not negative.
        rate: The VAT rate as a whole percent, an int that is not negative.

    Returns:
        The VAT in cents as an int.

    Raises:
        ValueError: If net or rate is negative.

    >>> vat_on_net(10000, 21)
    2100
    >>> vat_on_net(0, 21)
    0
    """
    if net < 0 or rate < 0:
        raise ValueError("net and rate must not be negative")
    return (net * rate + 50) // 100


def net_from_gross(gross, rate):
    """Return the net amount that is contained in a gross amount.

    The net amount is the gross amount times 100 divided by 100 plus the rate.
    It is rounded half up to a whole cent, so that a quotient ending in exactly
    half a cent goes up.

    Args:
        gross: The gross amount in cents, an int that is not negative.
        rate: The VAT rate as a whole percent, an int that is not negative.

    Returns:
        The net amount in cents as an int.

    Raises:
        ValueError: If gross or rate is negative.

    >>> net_from_gross(12100, 21)
    10000
    >>> net_from_gross(0, 9)
    0
    """
    if gross < 0 or rate < 0:
        raise ValueError("gross and rate must not be negative")
    divisor = 100 + rate
    return (gross * 200 + divisor) // (2 * divisor)


def reverse_charge_applies(seller_country, buyer_country, buyer_is_business):
    """Tell whether the buyer has to account for the VAT, not the seller.

    This is the case only when all three conditions hold: the buyer is a
    business, the two countries are different, and both countries are in
    TRADE_BLOC. In every other case the seller charges the VAT.

    Args:
        seller_country: Two-letter code of the seller's country.
        buyer_country: Two-letter code of the buyer's country.
        buyer_is_business: True when the buyer is a registered business.

    Returns:
        True when the reverse charge applies and False otherwise.

    >>> reverse_charge_applies("AA", "BB", True)
    True
    >>> reverse_charge_applies("AA", "AA", True)
    False
    """
    if not buyer_is_business:
        return False
    if seller_country == buyer_country:
        return False
    return seller_country in TRADE_BLOC and buyer_country in TRADE_BLOC


def invoice_vat(net, rate, reverse_charge=False):
    """Return the VAT amount that is printed on an invoice.

    When the reverse charge is in force the invoice shows 0 VAT whatever the
    rate is. Otherwise the amount is the VAT on the net amount, rounded half
    up to a whole cent.

    Args:
        net: The net amount in cents, an int that is not negative.
        rate: The VAT rate as a whole percent, an int that is not negative.
        reverse_charge: True when the reverse charge applies. Defaults to
            False.

    Returns:
        The VAT shown on the invoice, in cents.

    >>> invoice_vat(10000, 20)
    2000
    >>> invoice_vat(10000, 20, reverse_charge=True)
    0
    """
    if reverse_charge:
        return 0
    return vat_on_net(net, rate)
