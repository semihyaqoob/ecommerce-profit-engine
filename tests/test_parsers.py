from decimal import Decimal, InvalidOperation
from src.parsing import parse_german_decimal, parse_german_date, parse_decimal
import pytest
from datetime import datetime


def test_thousands_and_decimal():
    assert parse_german_decimal("1.234,56") == Decimal("1234.56")

def test_simple_decimal():
    assert parse_german_decimal("3,50") == Decimal("3.50")

def test_negative():
    assert parse_german_decimal("-12,50") == Decimal("-12.50")

def test_whitespace():
    assert parse_german_decimal(" 21,32 ") == Decimal("21.32")

def test_invalid_text_raises():
    with pytest.raises(InvalidOperation):
        parse_german_decimal("abc")

def test_unbekannter_monat():
    with pytest.raises(ValueError):
        parse_german_date("1. Foo 2026")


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


@pytest.mark.parametrize("value", [
    None,
    float("nan"),
    "--",
    ""
])
def test_leere_werte_ergeben_none(value):
    assert parse_german_decimal(value) is None

@pytest.mark.parametrize("betrag, umwandlung", [
    ("12.13", Decimal("12.13")),
    ("4.2", Decimal("4.2")),
    ("27", Decimal("27")),
    ("-0.38", Decimal("-0.38"))
])
def test_parse_decimal(betrag, umwandlung):
    assert parse_decimal(betrag) == umwandlung

@pytest.mark.parametrize("leer", [
    "",
    float("nan"),
    None
])
def test_leere_werte_ergeben_none_ecomsniper(leer):
    assert parse_decimal(leer) is None