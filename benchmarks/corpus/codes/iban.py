"""IBAN account numbers: check digits, validation and layout.

Only a small table of countries is known. An IBAN is the two letter country,
two check digits and the national account part (the BBAN).
"""

_LENGTHS = {"BE": 16, "CH": 21, "DE": 22, "ES": 24, "FR": 27, "GB": 22,
            "IT": 27, "NL": 18}


def _remainder(text):
    """Return the text as a number, with letters A=10 to Z=35, modulo 97."""
    digits = "".join(str(int(ch, 36)) for ch in text)
    return int(digits) % 97


def iban_expected_length(country):
    """Look up the total length of an IBAN for a country.

    The country is a two letter code in either case. The table covers BE, CH,
    DE, ES, FR, GB, IT and NL, and any other code is unknown.

    Args:
        country: The two letter country code.

    Returns:
        The number of characters in the whole IBAN, or None when the country
        is not in the table.

    >>> iban_expected_length("de")
    22
    >>> iban_expected_length("US") is None
    True
    """
    return _LENGTHS.get(country.upper())


def iban_check_digits(country, bban):
    """Compute the two check digits for a country code and account part.

    The text is the BBAN, the country code and "00", with letters turned into
    the numbers 10 to 35. The check digits are 98 minus that number modulo
    97, written as exactly two characters with a leading zero when the value
    is below 10.

    Args:
        country: The two letter country code, in either case.
        bban: The national account part, letters and digits without spaces.

    Returns:
        The check digits as a two character string.

    Raises:
        ValueError: If country is not two letters or bban is empty or has a
            character that is not an ASCII letter or digit.

    >>> iban_check_digits("GB", "WEST12345698765432")
    '82'
    >>> iban_check_digits("DE", "370400440532013000")
    '89'
    """
    if len(country) != 2 or not country.isalpha() or not country.isascii():
        raise ValueError("country must be two letters")
    if not bban or not bban.isascii() or not bban.isalnum():
        raise ValueError("bban must be letters and digits")
    value = 98 - _remainder((bban + country + "00").upper())
    return "%02d" % value


def iban_valid(iban):
    """Tell whether an IBAN is well formed and its check digits are right.

    Spaces are ignored and letters may be in either case. The country must be
    in the table of iban_expected_length, the length must match it exactly,
    positions 3 and 4 must be digits and the number built by moving the first
    four characters to the end must leave a remainder of 1 modulo 97. Any text
    that fails a rule gives False instead of an error.

    Args:
        iban: The text to test.

    Returns:
        True for a valid IBAN and False otherwise.

    >>> iban_valid("GB82 WEST 1234 5698 7654 32")
    True
    >>> iban_valid("GB83WEST12345698765432")
    False
    """
    text = iban.replace(" ", "").upper()
    if not text.isascii() or not text.isalnum() or not text[:2].isalpha():
        return False
    if len(text) != iban_expected_length(text[:2]) or not (text[2:4].isascii() and text[2:4].isdigit()):
        return False
    return _remainder(text[4:] + text[:4]) == 1


def iban_format(iban):
    """Write an IBAN in the printed layout of blocks of four characters.

    Spaces in the input are dropped and letters are made upper case. The
    blocks are cut from the left, so only the last block can be shorter than
    four characters. The check digits are not tested.

    Args:
        iban: The IBAN, with or without spaces.

    Returns:
        The upper case IBAN with a single space between blocks.

    >>> iban_format("gb82west12345698765432")
    'GB82 WEST 1234 5698 7654 32'
    >>> iban_format("DE89 3704 0044 0532 0130 00")
    'DE89 3704 0044 0532 0130 00'
    """
    text = iban.replace(" ", "").upper()
    return " ".join(text[i:i + 4] for i in range(0, len(text), 4))
