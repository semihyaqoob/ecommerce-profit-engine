import pandas as pd
from src.ebay_parser import filter_orders

def test_filter_orders_behaelt_nur_bestellungen():
    transaktionen = pd.DataFrame({
        "Typ": ["Bestellung", "Andere Gebühr", "Auszahlung"]
    })

    ergebnis = filter_orders(transaktionen)

    assert len(ergebnis) == 1

