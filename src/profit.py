import pandas as pd
from decimal import Decimal

def gewinn_or_none(zeile: pd.Series) -> Decimal | None:
    """Berechnet den Gewinn einer Bestellung, None wenn der Einkaufspreis fehlt"""
    if pd.isna(zeile["cogs"]):
        return None
    return zeile["netto"] + zeile["anzeigengebuehr"] + zeile["rueckerstattung"] - zeile["cogs"]

def ist_voll_erstattet(zeile: pd.Series) -> bool:
    if not pd.isna(zeile["cogs"]):
        return False
    
    return abs(zeile["netto"] + zeile["rueckerstattung"]) <= Decimal("1")

        

def calculate_profit(ebay: pd.DataFrame, ecom: pd.DataFrame) -> pd.DataFrame:
    """Kalkuliert den profit pro Betsellung"""

    ergebnis = ebay.join(ecom, how="left")

    ergebnis["missing_cogs"] = ergebnis["missing_cogs"].fillna(True)
    ergebnis["cashback"] = ergebnis["cashback"].fillna(False)

    ergebnis["voll_erstattet"] = ergebnis.apply(ist_voll_erstattet, axis=1)

    ergebnis.loc[ergebnis["voll_erstattet"], "cogs"] = Decimal("0")
    ergebnis.loc[ergebnis["voll_erstattet"], "missing_cogs"] = False

    ergebnis["gewinn"] = ergebnis.apply(gewinn_or_none, axis=1)

    return ergebnis

    
       

