from decimal import Decimal
import pandas as pd
from src.loader import nan_zu_none
from sqlalchemy.orm import Session
from src.database import init_db, Order
from src.loader import nan_zu_none, import_orders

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