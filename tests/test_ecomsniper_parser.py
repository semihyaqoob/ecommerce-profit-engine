import pandas as pd
from decimal import Decimal
from src.ecomsniper_parser import combine_exports, convert_ecom_amounts, convert_ecom_dates, add_flags, decode_sku, build_ecom_orders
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


def test_build_ecom_orders():
    bestellungen = pd.DataFrame({
    "eBay Username": ["konto_a", "konto_a"],
    "Date of Sale": [datetime(2026, 8, 24), datetime(2026, 12, 9)],
    "Ebay Order Id#": ["11-11111-11111", "22-22222-22222"],
    "Item Name": ["Fahnenseil", "Zahnbuerste"],
    "Ebay Sku": ["QjBGQ0MyTjNEUw==", None],
    "Quantity Sold": ["1", "2"],
    "Order Earnings": [Decimal("12.13"), Decimal("5.05")],
    "Grand Total Currency": ["EUR", "eur"],
    "Grand Total": [Decimal("8.99"), None],
    "Amazon Order Id#": ["304-8188529-3845103", "cb 30"],
    "Fulfillment Date": ["24. August 2026", None],
    "Amazon Sku": ["B0FCC2N3DS", None],
    "Profit": [Decimal("3.14"), Decimal("5.05")],
    "Action": [None, None],
    "cashback": [False, True],
    "missing_cogs": [False, True],
})

    ergebnis = build_ecom_orders(bestellungen)

    assert list(ergebnis.columns) == ["account", "sale_date", "item_name", "product_id", "quantity_sold", "order_earnings", "cogs", "ecom_profit", "cashback", "missing_cogs"]
    assert ergebnis.loc["11-11111-11111", "product_id"] == "B0FCC2N3DS"
    assert ergebnis.loc["22-22222-22222", "quantity_sold"] == 2
    assert pd.isna(ergebnis.loc["22-22222-22222", "product_id"])
