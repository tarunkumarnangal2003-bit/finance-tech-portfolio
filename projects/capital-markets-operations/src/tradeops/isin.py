"""ISIN validation.

An ISIN (International Securities Identification Number, ISO 6166) has 12 characters:
    2 letters  - country code (e.g. CA, US)
    9 chars    - national security identifier (letters or digits)
    1 digit    - check digit

The check digit uses the Luhn algorithm after converting letters to numbers
(A=10, B=11, ... Z=35). Operations teams validate identifiers like this because a
single mistyped character can send a trade to the wrong security.
"""

import re

_ISIN_PATTERN = re.compile(r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$")


def _to_digits(text: str) -> str:
    """Replace every letter with its two-digit number (A=10 ... Z=35)."""
    return "".join(str(int(ch, 36)) for ch in text)


def _luhn_check_digit(digits: str) -> int:
    """Return the Luhn check digit for a string of digits.

    Working from the rightmost digit, double every second digit
    (starting with the rightmost one, because the check digit is not there yet),
    subtract 9 from any result above 9, and add everything up.
    The check digit is the amount needed to reach the next multiple of 10.
    """
    total = 0
    for position, ch in enumerate(reversed(digits)):
        value = int(ch)
        if position % 2 == 0:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return (10 - total % 10) % 10


def isin_check_digit(first_eleven: str) -> int:
    """Compute the check digit for the first 11 characters of an ISIN."""
    if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}", first_eleven):
        raise ValueError(f"Expected 2 letters + 9 alphanumerics, got {first_eleven!r}")
    return _luhn_check_digit(_to_digits(first_eleven))


def make_isin(country: str, nsin: str) -> str:
    """Build a valid ISIN from a country code and a 9-character national id."""
    body = f"{country.upper()}{nsin.upper()}"
    return body + str(isin_check_digit(body))


def is_valid_isin(value: object) -> bool:
    """True if value is a correctly formatted ISIN with a correct check digit."""
    if not isinstance(value, str) or not _ISIN_PATTERN.match(value):
        return False
    return isin_check_digit(value[:11]) == int(value[11])
