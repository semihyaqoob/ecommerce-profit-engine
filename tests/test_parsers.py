from decimal import Decimal, InvalidOperation
from src.parsing import parse_german_decimal
import pytest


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