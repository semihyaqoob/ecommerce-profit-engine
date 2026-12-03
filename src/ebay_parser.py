import pandas as pd
from src.parsing import parse_german_decimal

def load_ebay_csv(path: str) -> pd.DataFrame:
    """Liest einen ebay transaktionsbericht ein"""
    bericht = pd.read_csv(path, sep=";", encoding="utf-8-sig", skiprows=11, dtype=str)

    return bericht

def filter_orders(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Nimmt eine tabelle und filtert daraus nur die zeilen der bestellung"""
    filtriert = transaktionen[transaktionen["Typ"] == "Bestellung"]

    return filtriert

def convert_amounts(transaktionen, spalten: list[str]) -> pd.DataFrame:
    ergebnis = transaktionen.copy()

    for spalte in spalten:
        ergebnis[spalte] = ergebnis[spalte].apply(parse_german_decimal)

    return ergebnis
