import pandas as pd
from decimal import Decimal
from src.ebay_parser import filter_orders, convert_amounts, convert_dates
from datetime import datetime

def test_filter_orders_behaelt_nur_bestellungen():
    transaktionen = pd.DataFrame({
        "Typ": ["Bestellung", "Andere Gebühr", "Auszahlung"]
    })

    ergebnis = filter_orders(transaktionen)

    assert len(ergebnis) == 1

def test_convert_amounts_wandelt_betraege_um():
    betraege = pd.DataFrame({
        "Betrag abzügl. Kosten": ["58,34","--"]
    })

    ergebnis = convert_amounts(betraege, ["Betrag abzügl. Kosten"])

    assert ergebnis["Betrag abzügl. Kosten"].iloc[0] == Decimal("58.34")
    assert ergebnis["Betrag abzügl. Kosten"].iloc[1] is None

def test_convert_dates_wandelt_datume_um():
    datume = pd.DataFrame({
        "Datum der Transaktionserstellung": ["26. Nov. 2026", "16. Aug 2026"],
        "Typ": ["Bestellung", "Bestellung"]
    })

    ergebnis = convert_dates(datume)

    assert ergebnis["Datum der Transaktionserstellung"].iloc[0] == datetime(2026, 11, 26)
    assert ergebnis["Datum der Transaktionserstellung"].iloc[1] == datetime(2026, 8, 16)