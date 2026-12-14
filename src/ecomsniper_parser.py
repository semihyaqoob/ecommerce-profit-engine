import pandas as pd
from decimal import Decimal
from src.parsing import parse_decimal
import base64
from glob import glob

ECOM_BETRAGSSPALTEN = ["Order Earnings", "Grand Total", "Profit"]

def load_ecom_csvs(ordner: str) -> list[pd.DataFrame]:
    """Lädt imports von Ecomsniper und packt sie in eine Liste nach dem einlesen als DataFrame"""
    pfade = sorted(glob(ordner + "/ebayOrders*.csv"))

    exports = []

    for pfad in pfade:
        tabelle = pd.read_csv(pfad, dtype=str)
        exports.append(tabelle)

    return exports


def combine_exports(exports: list[pd.DataFrame]) -> pd.DataFrame:
    """Kombiniert mehrere Ecomsniper-exporttabellen zu einer Tabelle"""
    kombo = pd.concat(exports, ignore_index=True)
    kombo = kombo.drop_duplicates(subset="Ebay Order Id#", keep="last")

    return kombo


def convert_ecom_amounts(tabelle: pd.DataFrame, spalten: list[str]) -> pd.DataFrame:
    """Wandelt die angegebenen Spalten von Text in Decimal um, leere Werte werden None"""
    ergebnis = tabelle.copy()

    for spalte in spalten:
        ergebnis[spalte] = ergebnis[spalte].apply(parse_decimal)

    return ergebnis


def convert_ecom_dates(tabelle: pd.DataFrame) -> pd.DataFrame:
    """Wandelt die Datume von text in datetime um"""
    ergebnis = tabelle.copy()

    ergebnis["Date of Sale"] = pd.to_datetime(ergebnis["Date of Sale"], format="%d. %b %Y")

    return ergebnis


def add_flags(tabelle: pd.DataFrame) -> pd.DataFrame:
    """fügt zwei spalten hin zu: Cashback und missing cogs"""
    ergebnis = tabelle.copy()

    #cashback
    ergebnis["cashback"] = ergebnis["Amazon Order Id#"].str.contains("cb|cashback", case=False, na=False)

   #missing_cogs
    ergebnis["missing_cogs"] = ergebnis["Grand Total"].isna()

    return ergebnis


def decode_sku(sku: str | float | None) -> str | None:
    """Dekodiert die Base64-kodierte eBay-SKU zur Amazon-ASIN. Leere Werte werden None."""
    if sku is None or pd.isna(sku):
        return None
    
    decodiert = base64.b64decode(sku).decode()

    return decodiert


def build_ecom_orders(tabelle: pd.DataFrame) -> pd.DataFrame:
    """Gibt eine Tabelle zurück mit allen relevanten daten von Ecomsniper"""
    ergebnis = tabelle.copy()

    ergebnis["product_id"] = ergebnis["Ebay Sku"].apply(decode_sku)

    ergebnis["Quantity Sold"] = ergebnis["Quantity Sold"].astype(int)


    ergebnis = ergebnis[[
    "Ebay Order Id#",
    "eBay Username",
    "Date of Sale",
    "Item Name",
    "product_id",
    "Quantity Sold",
    "Order Earnings",
    "Grand Total",
    "Profit",
    "cashback",
    "missing_cogs",
]]

    ergebnis = ergebnis.rename(columns={"eBay Username": "account", "Date of Sale": "sale_date", "Item Name": "item_name", "Quantity Sold": "quantity_sold", "Order Earnings": "order_earnings", "Profit": "ecom_profit", "Ebay Order Id#": "order_id", "Grand Total": "cogs"})

    ergebnis = ergebnis.set_index("order_id")

    return ergebnis


def parse_ecomsniper(ordner: str) -> pd.DataFrame:
    """Lädt alle EcomSniper-Exporte aus dem Ordner und gibt eine bereinigte Tabelle mit einer Zeile pro Bestellung zurück."""
    exporte = load_ecom_csvs(ordner)
    kombiniert = combine_exports(exporte)
    betraege = convert_ecom_amounts(kombiniert, ECOM_BETRAGSSPALTEN)
    daten = convert_ecom_dates(betraege)
    flags = add_flags(daten)
    tabelle = build_ecom_orders(flags)

    return tabelle


    