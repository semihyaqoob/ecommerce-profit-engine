import pandas as pd
from decimal import Decimal
from src.ebay_parser import filter_orders, convert_amounts, convert_dates, build_orders, parse_german_decimal, build_items, build_ad_fees, build_account_expenses, build_refunds, combine_orders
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


def test_build_orders():
    bestellungen = pd.DataFrame({
        "Bestellnummer": ["22-15314-49031" ,"22-15314-49031" , "22-15314-49031", "11-11111-11111"],
        "Datum der Transaktionserstellung": [datetime(2026, 11, 25), datetime(2026, 11, 25), datetime(2026, 11, 25), datetime(2026, 11, 28)],
        "Betrag abzügl. Kosten": [Decimal("58.34"),None, None, Decimal("20.00")],
        "Zwischensumme Artikel": [None, Decimal("46.99"), Decimal("22.99"), Decimal("25.00")],
        "Fixer Anteil der Verkaufsprovision": [None, Decimal("-0.54"), None, Decimal("-0.35")],
        "Variabler Anteil der Verkaufsprovision": [None, Decimal("-7.27"), Decimal("-3.83"), Decimal("-2.80")]
    })

    ergebnis = build_orders(bestellungen)

    assert len(ergebnis) == 2
    assert ergebnis.loc["22-15314-49031", "netto"] == Decimal("58.34")
    assert ergebnis.loc["22-15314-49031", "zwischensumme"] == Decimal("69.98")
    assert ergebnis.loc["22-15314-49031", "provision_fix"] == Decimal("-0.54")
    assert ergebnis.loc["22-15314-49031", "provision_variabel"] == Decimal("-11.10")
        


def test_netto_null():
    nulltest = pd.DataFrame({
    "Bestellnummer": ["212","212"],
    "Betrag abzügl. Kosten": [None,None],
    "Datum der Transaktionserstellung": [datetime(2026, 11, 25), datetime(2026, 11, 25)],
    "Zwischensumme Artikel": [None, None],
    "Fixer Anteil der Verkaufsprovision": [None, None],
    "Variabler Anteil der Verkaufsprovision": [None, None]
    })

    nulltest = build_orders(nulltest)

    assert nulltest.loc["212","netto"] is None

def test_real_null():
    assert parse_german_decimal("0,00") == Decimal("0.00")

def test_build_items():
    bpitems = pd.DataFrame({
        "Bestellnummer": ["22-15314-49031", "22-15314-49031", "22-15314-49031", "11-11111-11111"],
        "Artikelnr.": ["--", "198544181176", "198718981187", "198507797072"],
        "Stückzahl": ["--", "1", "1", "2"],
        "Zwischensumme Artikel": [None, Decimal("46.99"), Decimal("22.99"), Decimal("37.98")],
    })

    ergebnis = build_items(bpitems)

    assert len(ergebnis) == 3

def test_build_ad_fees():
    anzeigen = pd.DataFrame({
        "Typ": ["Andere Gebühr", "Andere Gebühr", "Andere Gebühr", "Bestellung"],
        "Beschreibung": ["Gebühr für Basis-Anzeigen", "Gebühr für Basis-Anzeigen", "Angebotsgebühr", "--"],
        "Bestellnummer": ["11-11111-11111", "11-11111-11111", "--", "22-22222-22222"],
        "Betrag abzügl. Kosten": [Decimal("-1.27"), Decimal("-0.50"), Decimal("-0.06"), Decimal("30.00")]
    })

    ergebnis = build_ad_fees(anzeigen)
    assert len(ergebnis) == 1
    assert ergebnis.loc["11-11111-11111", "anzeigengebuehr"] == Decimal("-1.77")

def test_build_account_expenses():
    zeilen = pd.DataFrame({
        "Typ": ["Andere Gebühr", "Andere Gebühr", "Andere Gebühr", "Bestellung", "Andere Gebühr"],
        "Beschreibung": ["Angebotsgebühr", "Angebotsgebühr", "Top-Shop: Abonnementgebühr 1. - 31. Oct", "--", "Gebühr für Basis-Anzeigen"],
        "Bestellnummer": ["--", "--", "--", "22-22222-22222", "22-22222-22222"],
        "Betrag abzügl. Kosten": [Decimal("-0.06"), Decimal("-0.06"), Decimal("-95.14"), Decimal("30.00"), Decimal("-3.54")]
    })

    ergebnis = build_account_expenses(zeilen)

    assert len(ergebnis) == 3
    assert ergebnis["Betrag abzügl. Kosten"].sum() == Decimal("-95.26")

def test_build_refunds():
    zeilen = pd.DataFrame({
        "Typ": ["Rückerstattung", "Rückerstattung", "Fall", "Bestellung", "Andere Gebühr"],
                "Bestellnummer": ["22-22222-22222", "22-22222-22222", "22-22222-55555", "22-22222-88888", "--"],
                "Betrag abzügl. Kosten": [Decimal("-11.99"), Decimal("11.99"), Decimal("-23.14"), Decimal("30.00"), Decimal("-3.54")]
    })

    ergebnis = build_refunds(zeilen)

    assert len(ergebnis) == 2
    assert ergebnis.loc["22-22222-22222", "rueckerstattung"] == Decimal("0")
    assert ergebnis.loc["22-22222-55555", "rueckerstattung"] == Decimal("-23.14")

def test_combine_orders():
    bestellungen = pd.DataFrame({
        "netto": [Decimal("50.00"), Decimal("30.00")]}, index=["11-11111-11111", "22-22222-22222"])

    anzeigen = pd.DataFrame({
        "anzeigengebuehr": [Decimal("-2.00")]}, index=["11-11111-11111"])

    erstattungen = pd.DataFrame({
            "rueckerstattung": [Decimal("-30.00")]}, index=["22-22222-22222"])

    kombonation = combine_orders(bestellungen, anzeigen, erstattungen) 

    assert len(kombonation) == 2
    assert kombonation.loc["11-11111-11111", "anzeigengebuehr"] == Decimal("-2.00")
    assert kombonation.loc["22-22222-22222", "rueckerstattung"] == Decimal("-30.00")
    assert kombonation.loc["11-11111-11111", "rueckerstattung"] == Decimal("0")
    assert kombonation.loc["22-22222-22222", "anzeigengebuehr"] == Decimal("0")