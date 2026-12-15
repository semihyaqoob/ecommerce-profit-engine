from decimal import Decimal

import pandas as pd
from sqlalchemy import delete
from sqlalchemy.orm import Session
from sqlalchemy.engine import Engine
from src.database import Order, OrderItem, AccountExpense, ImportBatch

def nan_zu_none(wert: object) -> object:
    """Wandelt alle NaNs in None um"""

    if pd.isna(wert):
        return None

    return wert

def import_orders(session: Session, ergebnis: pd.DataFrame) -> tuple[int, int]:
    """Importiert die Bestellungen in die Datenbank und gibt die anzahl der neuen un aktualisierten einträge"""

    neu, aktualisiert = 0, 0

    for bestellnummer, zeile in ergebnis.iterrows():
        bestellung = session.get(Order, bestellnummer)
        if bestellung is None:
            bestellung = Order(ebay_order_id=bestellnummer)
            session.add(bestellung)
            neu += 1
        else:
            aktualisiert += 1

        bestellung.order_date = nan_zu_none(zeile["order_date"])
        bestellung.account = nan_zu_none(zeile["account"])
        bestellung.ebay_gross_revenue = nan_zu_none(zeile["zwischensumme"])
        bestellung.ebay_fee_fixed = nan_zu_none(zeile["provision_fix"])
        bestellung.ebay_fee_variable = nan_zu_none(zeile["provision_variabel"])
        bestellung.ebay_ad_fee = nan_zu_none(zeile["anzeigengebuehr"])
        bestellung.refund_net = nan_zu_none(zeile["rueckerstattung"])
        bestellung.ebay_net_amount = nan_zu_none(zeile["netto"])
        bestellung.ecomsniper_earnings = nan_zu_none(zeile["order_earnings"])
        bestellung.amazon_cost = nan_zu_none(zeile["cogs"])
        bestellung.net_profit = nan_zu_none(zeile["gewinn"])
        bestellung.cashback = nan_zu_none(zeile["cashback"])
        bestellung.missing_cogs = nan_zu_none(zeile["missing_cogs"])
        bestellung.voll_erstattet = nan_zu_none(zeile["voll_erstattet"])

    return neu, aktualisiert


def import_items(session: Session, artikel: pd.DataFrame) -> int:
    session.execute(delete(OrderItem))
    anzahl = 0

    for index, zeile in artikel.iterrows():
        item = OrderItem(
            ebay_order_id=zeile["Bestellnummer"].strip(),
            ebay_item_number=nan_zu_none(zeile["Artikelnr."]),
            title=zeile["Angebotstitel"],
            sku=nan_zu_none(zeile["Bestandseinheit"]),
            quantity=int(zeile["Stückzahl"]),
            item_gross_price=nan_zu_none(zeile["Zwischensumme Artikel"])
        )
        session.add(item)
        anzahl += 1

    return anzahl

def import_expenses(session: Session, gebuehren: pd.DataFrame) -> int:
    session.execute(delete(AccountExpense))
    anzahl = 0

    for index, zeile in gebuehren.iterrows():
        gebuehr = AccountExpense(
            expense_date=zeile["Datum der Transaktionserstellung"],
            expense_type=zeile["Typ"],
            description=nan_zu_none(zeile["Beschreibung"]),
            amount=zeile["Betrag abzügl. Kosten"]
        )
        session.add(gebuehr)
        anzahl += 1

    return anzahl


def run_import(engine: Engine, ergebnis: pd.DataFrame, artikel: pd.DataFrame, kontokosten: pd.DataFrame, dateiname: str) -> tuple[int, int, int, int]: 
    with Session(engine) as session:
        neu, aktualisiert = import_orders(session, ergebnis)
        session.flush()

        anzahl_items = import_items(session, artikel)
        anzahl_expenses = import_expenses(session, kontokosten)

        audits = ImportBatch(
            source_type="ebay+ecomsniper",
            file_name=dateiname,
            rows_processed=len(ergebnis),
            rows_inserted=neu,
            rows_updated=aktualisiert,
        )
        session.add(audits)
        session.commit()

    return neu, aktualisiert, anzahl_items, anzahl_expenses


        
