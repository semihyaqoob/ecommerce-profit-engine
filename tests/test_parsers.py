from decimal import Decimal, InvalidOperation
from src.parsing import parse_german_decimal, parse_german_date
import pytest
from datetime import datetime


def test_thousands_and_decimal():
    assert parse_german_decimal("1.234,56") == Decimal("1234.56")

def test_simple_decimal():
    assert parse_german_decimal("3,50") == Decimal("3.50")

def test_negative():
    assert parse_german_decimal("-12,50") == Decimal("-12.50")

def test_dashes_are_none():
    assert parse_german_decimal("--") is None

def test_empty_and_none():
    assert parse_german_decimal("") is None
    assert parse_german_decimal(None) is None

def test_whitespace():
    assert parse_german_decimal(" 21,32 ") == Decimal("21.32")

def test_invalid_text_raises():
    with pytest.raises(InvalidOperation):
        parse_german_decimal("abc")


@pytest.mark.parametrize("text, erwartet", [
    ("5. Jan. 2026", datetime(2026, 1, 5)),
    ("5. Jan 2026", datetime(2026, 1, 5)),
    ("5. Feb. 2026", datetime(2026, 2, 5)),
    ("5. Feb 2026", datetime(2026, 2, 5)),

    ("5. März 2026", datetime(2026, 3, 5)),
    ("5. Mar 2026", datetime(2026, 3, 5)),
    ("5. Apr. 2026", datetime(2026, 4, 5)),
    ("5. Apr 2026", datetime(2026, 4, 5)),

    ("5. Mai 2026", datetime(2026, 5, 5)),
    ("5. May 2026", datetime(2026, 5, 5)),
    ("5. Juni 2026", datetime(2026, 6, 5)),
    ("5. Jun 2026", datetime(2026, 6, 5)),

    ("5. Juli 2026", datetime(2026, 7, 5)),
    ("5. Jul 2026", datetime(2026, 7, 5)),
    ("5. Aug. 2026", datetime(2026, 8, 5)),
    ("16. Aug 2026", datetime(2026, 8, 16)),

    ("1. Sept. 2026", datetime(2026, 9, 1)),
    ("5. Sep 2026", datetime(2026, 9, 5)),
    ("5. Okt. 2026", datetime(2026, 10, 5)),
    ("24. Oct 2026", datetime(2026, 10, 24)),

    ("26. Nov. 2026", datetime(2026, 11, 26)),
    ("5. Nov 2026", datetime(2026, 11, 5)),
    ("5. Dez. 2026", datetime(2026, 12, 5)),
    ("5. Dec 2026", datetime(2026, 12, 5)),
])
def test_monate_ebay_es(text, erwartet):
    assert parse_german_date(text) == erwartet


def test_unbekannter_monat():
    with pytest.raises(ValueError):
        parse_german_date("1. Foo 2026")