from decimal import Decimal
import pandas as pd
from src.loader import nan_zu_none
from sqlalchemy import select
from sqlalchemy.orm import Session
from src.database import init_db, Order, AccountExpense, ImportBatch
from src.loader import nan_zu_none, import_orders, import_items, import_expenses, run_import

def test_nan_zu_none():

    assert nan_zu_none(Decimal("5.00")) == Decimal("5.00")
    assert nan_zu_none(float("nan")) is None
    assert nan_zu_none(None) is None


def test_import_orders():
    engine = init_db("sqlite:///:memory:")

    ergebnis = pd.DataFrame(
        {
            "order_date": [pd.Timestamp("2026-11-01"), pd.Timestamp("2026-11-02")],
            "account": ["konto_a", float("nan")],
            "zwischensumme": [Decimal("60.00"), Decimal("20.00")],
            "provision_fix": [Decimal("-0.35"), Decimal("-0.35")],
            "provision_variabel": [Decimal("-7.65"), Decimal("-2.55")],
            "anzeigengebuehr": [Decimal("-2.00"), Decimal("0")],
            "rueckerstattung": [Decimal("0"), Decimal("0")],
            "netto": [Decimal("50.00"), Decimal("17.10")],
            "order_earnings": [Decimal("50.00"), float("nan")],
            "cogs": [Decimal("30.00"), float("nan")],
            "gewinn": [Decimal("18.00"), float("nan")],
            "cashback": [False, False],
            "missing_cogs": [False, True],
            "voll_erstattet": [False, False],
        },
        index=["A", "F"],
    )

    with Session(engine) as session:
        neu, aktualisiert = import_orders(session, ergebnis)
        session.commit()

    
        assert neu == 2
        assert aktualisiert == 0
        a = session.get(Order, "A")
        assert a.net_profit == Decimal("18.00")

        f = session.get(Order, "F")
        assert f.net_profit is None
        assert f.account is None
        assert f.missing_cogs is True

        neu, aktualisiert = import_orders(session, ergebnis)
        session.commit()

        assert neu == 0
        assert aktualisiert == 2

def test_import_items():
    engine = init_db("sqlite:///:memory:")

    artikel = pd.DataFrame(
        {
            "Bestellnummer": ["A", "A", "B"],
            "Artikelnr.": ["111", "222", "333"],
            "Angebotstitel": ["Lampe", "Kabel", "Tasse"],
            "Bestandseinheit": ["sku1", "sku2", "sku3"],
            "Stückzahl": ["1", "2", "1"],
            "Zwischensumme Artikel": [Decimal("20.00"), Decimal("10.00"), Decimal("8.50")],
        }
    )

    with Session(engine) as session:
        session.add(Order(ebay_order_id="A", order_date=pd.Timestamp("2026-11-01")))
        session.add(Order(ebay_order_id="B", order_date=pd.Timestamp("2026-11-02")))
        session.commit()

        anzahl = import_items(session, artikel)
        session.commit()

        assert anzahl == 3
        assert len(session.get(Order, "A").items) == 2
        assert session.get(Order, "A").items[1].quantity == 2

        anzahl = import_items(session, artikel)
        session.commit()

        #Runde 2:
        assert len(session.get(Order, "A").items) == 2


def test_import_expenses():
    engine = init_db("sqlite:///:memory:")

    kontokosten = pd.DataFrame(
        {
            "Datum der Transaktionserstellung": [pd.Timestamp("2026-11-01"), pd.Timestamp("2026-11-15")],
            "Typ": ["Gebühr", "Gebühr"],
            "Beschreibung": ["Shop-Abo", float("nan")],
            "Betrag abzügl. Kosten": [Decimal("-39.95"), Decimal("-1.20")],
        }
    )

    with Session(engine) as session:
        anzahl = import_expenses(session, kontokosten)
        session.commit()

        #Runde 1:
        assert anzahl == 2
        alle = session.scalars(select(AccountExpense)).all()
        assert len(alle) == 2

        anzahl = import_expenses(session, kontokosten)
        session.commit()

        #Runde 2:
        alle = session.scalars(select(AccountExpense)).all()
        assert len(alle) == 2


def test_run_import():
    engine = init_db("sqlite:///:memory:")

    ergebnis = pd.DataFrame(
        {
            "order_date": [pd.Timestamp("2026-11-01")],
            "account": ["konto_a"],
            "zwischensumme": [Decimal("60.00")],
            "provision_fix": [Decimal("-0.35")],
            "provision_variabel": [Decimal("-7.65")],
            "anzeigengebuehr": [Decimal("-2.00")],
            "rueckerstattung": [Decimal("0")],
            "netto": [Decimal("50.00")],
            "order_earnings": [Decimal("50.00")],
            "cogs": [Decimal("30.00")],
            "gewinn": [Decimal("18.00")],
            "cashback": [False],
            "missing_cogs": [False],
            "voll_erstattet": [False],
        },
        index=["A"],
    )
    artikel = pd.DataFrame(
        {
            "Bestellnummer": ["A"],
            "Artikelnr.": ["111"],
            "Angebotstitel": ["Lampe"],
            "Bestandseinheit": ["sku1"],
            "Stückzahl": ["1"],
            "Zwischensumme Artikel": [Decimal("60.00")],
        }
    )
    kontokosten = pd.DataFrame(
        {
            "Datum der Transaktionserstellung": [pd.Timestamp("2026-11-01")],
            "Typ": ["Gebühr"],
            "Beschreibung": ["Shop-Abo"],
            "Betrag abzügl. Kosten": [Decimal("-39.95")],
        }
    )

    ergebnis1 = run_import(engine, ergebnis, artikel, kontokosten, "test.csv")
    ergebnis2 = run_import(engine, ergebnis, artikel, kontokosten, "test.csv")

    with Session(engine) as session:
        batches = session.scalars(select(ImportBatch)).all()

        assert ergebnis1 == (1, 0, 1, 1)
        assert ergebnis2 == (0, 1, 1, 1)
        assert len(batches) == 2
        assert batches[1].rows_updated == 1
