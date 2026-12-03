import pandas as pd

def load_ebay_csv(path: str) -> pd.DataFrame:
    """Liest einen ebay transaktionsbericht ein"""
    bericht = pd.read_csv(path, sep=";", encoding="utf-8-sig", skiprows=11, dtype=str)

    return bericht

def filter_orders(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Nimmt eine tabelle und filtert daraus nur die zeilen der bestellung"""
    filtriert = transaktionen[transaktionen["Typ"] == "Bestellung"]

    return filtriert