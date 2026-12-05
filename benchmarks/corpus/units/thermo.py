"""Temperature conversions and everyday temperature judgements.

All temperatures are numbers in the unit named by the function. Nothing here
keeps state or reads a sensor.
"""


def celsius_to_fahrenheit(celsius, digits=1):
    """Convert degrees Celsius to degrees Fahrenheit.

    The result is celsius times 9/5 plus 32, rounded to the given number of
    decimal places with Python's round. One decimal place is kept by default.

    Args:
        celsius: Temperature in degrees Celsius, any number.
        digits: Decimals to keep, an int that is not negative. Defaults to 1.

    Returns:
        The temperature in degrees Fahrenheit as a float.

    Raises:
        ValueError: If digits is negative.

    >>> celsius_to_fahrenheit(100)
    212.0
    >>> celsius_to_fahrenheit(-40)
    -40.0
    """
    if digits < 0:
        raise ValueError("digits must not be negative")
    return round(celsius * 9 / 5 + 32, digits)


def kelvin_from_celsius(celsius):
    """Convert degrees Celsius to kelvin.

    The result is celsius plus 273.15, rounded to 2 decimals. Absolute zero
    (-273.15 degrees) is allowed and gives 0.0; anything colder is rejected.

    Args:
        celsius: Temperature in degrees Celsius, at least -273.15.

    Returns:
        The temperature in kelvin as a float.

    Raises:
        ValueError: If celsius is below -273.15.

    >>> kelvin_from_celsius(25)
    298.15
    >>> kelvin_from_celsius(-273.15)
    0.0
    """
    if celsius < -273.15:
        raise ValueError("below absolute zero")
    return round(celsius + 273.15, 2)


def wind_chill_c(temp_c, wind_kmh):
    """Return the felt temperature in degrees Celsius for a cold, windy day.

    The formula only applies when the air temperature is at or below 10
    degrees and the wind is faster than 4.8 km/h. Then the result is
    13.12 + 0.6215 t - 11.37 v^0.16 + 0.3965 t v^0.16 rounded to 1 decimal,
    where t is the temperature and v the wind speed. In every other case the
    air temperature is returned unchanged, as a float.

    Args:
        temp_c: Air temperature in degrees Celsius.
        wind_kmh: Wind speed in km/h, not negative.

    Returns:
        The felt temperature in degrees Celsius as a float.

    Raises:
        ValueError: If wind_kmh is negative.

    >>> wind_chill_c(-10, 30)
    -19.5
    >>> wind_chill_c(15, 20)
    15.0
    """
    if wind_kmh < 0:
        raise ValueError("wind_kmh must not be negative")
    if temp_c <= 10 and wind_kmh > 4.8:
        gust = wind_kmh ** 0.16
        return round(13.12 + 0.6215 * temp_c - 11.37 * gust + 0.3965 * temp_c * gust, 1)
    return float(temp_c)


def temperature_band(celsius):
    """Name the comfort band of an air temperature.

    Below 0 is "freezing". From 0 up to but not including 10 is "cold", from
    10 up to but not including 20 is "mild", from 20 up to but not including
    30 is "warm", and 30 or more is "hot".

    Args:
        celsius: Air temperature in degrees Celsius, at least -273.15.

    Returns:
        One of "freezing", "cold", "mild", "warm" and "hot".

    Raises:
        ValueError: If celsius is below -273.15.

    >>> temperature_band(21.5)
    'warm'
    >>> temperature_band(-3)
    'freezing'
    """
    if celsius < -273.15:
        raise ValueError("below absolute zero")
    for limit, label in ((0, "freezing"), (10, "cold"), (20, "mild"), (30, "warm")):
        if celsius < limit:
            return label
    return "hot"
