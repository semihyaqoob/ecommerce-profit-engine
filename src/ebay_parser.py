import pandas as pd
from decimal import Decimal
from src.parsing import parse_german_decimal, parse_german_date

BETRAGSSPALTEN = ["Betrag abzügl. Kosten",
                  "Transaktionsbetrag (inkl. Kosten)",
                  "Zwischensumme Artikel",
                  "Verpackung und Versand",
                  "Vom Verkäufer eingezogene Steuer",
                  "Von eBay eingezogene Steuer",
                  "Fixer Anteil der Verkaufsprovision",
                  "Variabler Anteil der Verkaufsprovision",
                  "Gebühr für gesetzliche Betriebskosten",
                  "Gebühr für sehr hohe Quote an „nicht wie beschriebenen Artikeln“",
                  "Gebühr für unterdurchschnittlichen Servicestatus",
                  "Internationale Gebühr"
                  ]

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

def sum_or_none(werte: pd.Series) -> Decimal | None:
    """Summiert die Werte gibt aber None zurück wenn alle leer sind"""
    if werte.isna().all():
        return None
        
    return werte.sum()


def build_orders(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Fasst alle Bestellungszeilen in eine Zeile pro Bestellung um"""
    ergebnis = transaktionen.groupby("Bestellnummer").agg(
        netto=("Betrag abzügl. Kosten", sum_or_none),
        order_date=("Datum der Transaktionserstellung", "first"),
        zwischensumme=("Zwischensumme Artikel", sum_or_none),
        provision_fix=("Fixer Anteil der Verkaufsprovision", sum_or_none),
        provision_variabel=("Variabler Anteil der Verkaufsprovision", sum_or_none)
    )

    return ergebnis

def build_items(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Gibt nur die Zeilen mit echter Artikelnummer zurück, eine Zeile pro Artikel-Position"""
    ergebnis = transaktionen[transaktionen["Artikelnr."] != "--"]

    return ergebnis

def build_ad_fees(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """fasst alle anzeigegebühren einer bestellung in eine zeile pro bestellung"""
    anzeigen_zeilen = transaktionen[(transaktionen["Typ"] == "Andere Gebühr") & (transaktionen["Beschreibung"].str.strip() == "Gebühr für Basis-Anzeigen")]

    ergebnis = anzeigen_zeilen.groupby("Bestellnummer").agg(
        anzeigengebuehr=("Betrag abzügl. Kosten", sum_or_none)
    )

    return ergebnis

def build_account_expenses(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Gibt eine Tabelle mit allen Kontogebühren zurück"""
    accgebuehren_zeilen = transaktionen[(transaktionen["Bestellnummer"].str.strip() == "--") & (transaktionen["Typ"] == "Andere Gebühr")]
    ergebnis = accgebuehren_zeilen

    return ergebnis

def build_refunds(transaktionen: pd.DataFrame) -> pd.DataFrame:
    """Gibt eine Tabelle zurück mit allen Rückerstattungen, summiert Rückerstattungen und Fälle pro Bestellung."""
    refundzeilen = transaktionen[(transaktionen["Typ"].isin(["Rückerstattung", "Fall"])) & ((transaktionen["Bestellnummer"].str.strip() != "--"))]

    ergebnis = refundzeilen.groupby("Bestellnummer").agg(
        rueckerstattung=("Betrag abzügl. Kosten", sum_or_none)
    )

    return ergebnis

def combine_orders(bestellungen: pd.DataFrame, anzeigen: pd.DataFrame, erstattungen: pd.DataFrame) -> pd.DataFrame:
    """Joint alle relevanten daten in eine tabelle"""
    ergebnis = bestellungen.join(anzeigen, how="left")
    ergebnis = ergebnis.join(erstattungen, how="left")
    
    ergebnis["anzeigengebuehr"] = ergebnis["anzeigengebuehr"].fillna(Decimal("0"))
    ergebnis["rueckerstattung"] = ergebnis["rueckerstattung"].fillna(Decimal("0"))

    return ergebnis

def parse_ebay_report(path: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Bekommt den Transaktionsbericht von Ebay und gibt drei Tabellen mit gereinigten daten zurück"""
    raw = load_ebay_csv(path)
    werte = convert_amounts(raw, BETRAGSSPALTEN)
    daten = convert_dates(werte)
    bestellzeilen = filter_orders(daten)
    bestellungen = build_orders(bestellzeilen)
    artikel = build_items(bestellzeilen)
    anzeigen = build_ad_fees(daten)
    rueckerstattungen = build_refunds(daten)
    kontokosten = build_account_expenses(daten)
    kombo = combine_orders(bestellungen, anzeigen, rueckerstattungen)

    return kombo, artikel, kontokosten




