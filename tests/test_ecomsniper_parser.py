import pandas as pd
from decimal import Decimal
from src.ecomsniper_parser import combine_exports, convert_ecom_amounts, convert_ecom_dates, add_flags, decode_sku
from datetime import datetime
import pytest

def test_combine_exports():
    alt = pd.DataFrame({
        "Ebay Order Id#": ["A", "B"],
        "Grand Total": ["10.00", "20.00"]
    })

    neu = pd.DataFrame({
        "Ebay Order Id#": ["B", "C"],
        "Grand Total": ["27.00", "30.00"]
    })

    ergebnis = combine_exports([alt, neu])

    assert len(ergebnis) == 3
    assert ergebnis[ergebnis["Ebay Order Id#"] == "B"]["Grand Total"].iloc[0] == "27.00"

ECOM_BETRAGSSPALTEN = ["Order Earnings", "Grand Total", "Profit"]


def test_convert_ecom_amounts():
    bestellungen = pd.DataFrame({
        "Ebay Order Id#": ["A", "B", "C"],
        "Order Earnings": ["12.13", "27", "5.05"],
        "Grand Total": ["8.99", None, "4.2"],
        "Profit": ["3.14", "0.00", "-0.38"],
    })

    ergebnis = convert_ecom_amounts(bestellungen, ECOM_BETRAGSSPALTEN)

    assert ergebnis[ergebnis["Ebay Order Id#"] == "A"]["Order Earnings"].iloc[0] == Decimal("12.13")
    assert ergebnis[ergebnis["Ebay Order Id#"] == "B"]["Grand Total"].iloc[0] is None
    assert ergebnis[ergebnis["Ebay Order Id#"] == "C"]["Profit"].iloc[0] == Decimal("-0.38")
    assert ergebnis["Ebay Order Id#"].tolist() == ["A", "B", "C"]


def test_convert_ecom_dates():
    daten = pd.DataFrame({
        "Date of Sale": ["24. Aug 2026", "9. Dec 2026"]
    })

    ergebnis = convert_ecom_dates(daten)

    assert ergebnis["Date of Sale"].iloc[0] == datetime(2026, 8, 24)
    assert ergebnis["Date of Sale"].iloc[1] == datetime(2026, 12, 9)

def test_add_flags():
    bestellungen = pd.DataFrame({
        "Ebay Order Id#": ["A", "B", "C", "D", "E", "F"],
        "Amazon Order Id#": ["304-8188529-3845103", "cb 30", "5,72 cashback", "2 in 1 bestellung", None, " 304-6115299-3808345"],
        "Grand Total": [Decimal("8.99"), Decimal("9.94"), Decimal("40.42"), Decimal("33.23"), None, Decimal("11.97")],
    })

    ergebnis = add_flags(bestellungen)

    assert ergebnis["cashback"].tolist() == [False, True, True, False, False, False]
    assert ergebnis["missing_cogs"].tolist() == [False, False, False, False, True, False]


@pytest.mark.parametrize("leer", [
    None,
    float("nan")
])
def test_decode_sku_empty(leer):
    assert decode_sku(leer) is None 

def test_decode_sku():
    assert decode_sku("QjBGQ0MyTjNEUw==") == "B0FCC2N3DS"

    

