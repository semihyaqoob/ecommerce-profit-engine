import pandas as pd
from src.parsing import parse_german_decimal, parse_german_date

def load_ebay_csv(path: str) -> pd.DataFrame:
    """Liest einen ebay transaktionsbericht ein"""
    bericht = pd.read_csv(path, sep=";", encoding="utf-8-sig", skiprows=11, dtype=str)

    return bericht

def filter_orders(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Nimmt eine tabelle und filtert daraus nur die zeilen der bestellung"""
    filtriert = transaktionen[transaktionen["Typ"] == "Bestellung"]

    return filtriert

def convert_amounts(transaktionen, spalten: list[str]) -> pd.DataFrame:
    """Ändert die Zahlen in Decimal um"""
    ergebnis = transaktionen.copy()

    for spalte in spalten:
        ergebnis[spalte] = ergebnis[spalte].apply(parse_german_decimal)

    return ergebnis

def convert_dates(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Ändert die Datume in datetime um"""
    ergebnis = transaktionen.copy()

    ergebnis["Datum der Transaktionserstellung"] = ergebnis["Datum der Transaktionserstellung"].apply(parse_german_date)

    return ergebnis

def build_orders(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Fasst alle Bestellungszeilen in eine Zeile pro Bestellung um"""
    ergebnis = transaktionen.groupby("Bestellnummer").agg(
        netto=("Betrag abzügl. Kosten", "sum"),
        order_date=("Datum der Transaktionserstellung", "first")
    )

    return ergebnis


