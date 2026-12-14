import pandas as pd
from decimal import Decimal

def gewinn_or_none(zeile: pd.Series) -> Decimal | None:
    """Berechnet den Gewinn einer Bestellung, None wenn der Einkaufspreis fehlt"""
    if pd.isna(zeile["cogs"]):
        return None
    return zeile["netto"] + zeile["anzeigengebuehr"] + zeile["rueckerstattung"] - zeile["cogs"]


def calculate_profit(ebay: pd.DataFrame, ecom: pd.DataFrame) -> pd.DataFrame:
    """Kalkuliert den profit pro Betsellung"""

    ergebnis = ebay.join(ecom, how="left")

    ergebnis["missing_cogs"] = ergebnis["missing_cogs"].fillna(True)

    ergebnis["gewinn"] = ergebnis.apply(gewinn_or_none, axis=1)

    return ergebnis

    
       

