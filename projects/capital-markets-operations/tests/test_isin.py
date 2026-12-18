"""ISIN check-digit tests.

The two real ISINs below are used only as published test vectors for the
check-digit algorithm (Apple Inc. and Microsoft Corp. common shares). No market
data about them is used anywhere in the project.
"""

import pytest

from tradeops.isin import is_valid_isin, isin_check_digit, make_isin


@pytest.mark.parametrize("isin", ["US0378331005", "US5949181045"])
def test_known_real_isins_are_valid(isin):
    assert is_valid_isin(isin)


def test_check_digit_for_known_isin():
    assert isin_check_digit("US037833100") == 5


def test_one_wrong_character_is_caught():
    assert not is_valid_isin("US0378331006")   # wrong check digit
    assert not is_valid_isin("US0378331015")   # body digit changed


@pytest.mark.parametrize("bad", ["", "US037833100", "us0378331005", "US03783310055", None, 12345])
def test_malformed_values_are_rejected(bad):
    assert not is_valid_isin(bad)


def test_make_isin_round_trip():
    isin = make_isin("CA", "SIMEQ0001")
    assert len(isin) == 12 and isin.startswith("CASIMEQ0001")
    assert is_valid_isin(isin)


def test_check_digit_rejects_bad_body():
    with pytest.raises(ValueError):
        isin_check_digit("1234")
