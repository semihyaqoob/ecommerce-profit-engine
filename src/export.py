from pathlib import Path

import pandas as pd
from sqlalchemy.engine import Engine

EXPORT_ORDNER = Path("data/export")


def build_kostenstruktur(orders: pd.DataFrame, expenses: pd.DataFrame) -> pd.DataFrame:
    """Baut die Posten für den Wasserfall: wohin geht jeder Euro"""
    umsatz = orders["ebay_gross_revenue"].sum()
    provision = orders["ebay_fee_fixed"].sum() + orders["ebay_fee_variable"].sum()
    versand_sonstiges = orders["ebay_net_amount"].sum() - umsatz - provision

    posten = [
        (1, "Umsatz Artikel", umsatz),
        (2, "eBay-Provision", provision),
        (3, "Versand & Sonstiges", versand_sonstiges),
        (4, "Anzeigen", orders["ebay_ad_fee"].sum()),
        (5, "Erstattungen", orders["refund_net"].sum()),
        (6, "Einkauf", -orders["amazon_cost"].sum()),
        (7, "Kontogebühren", expenses["amount"].sum()),
    ]
    tabelle = pd.DataFrame(posten, columns=["reihenfolge", "posten", "betrag"])
    tabelle["betrag"] = tabelle["betrag"].round(2)
    tabelle = tabelle[tabelle["betrag"] != 0]
    return tabelle


def build_artikel_gewinn(orders: pd.DataFrame, items: pd.DataFrame) -> pd.DataFrame:
    """Gewinn pro Artikel-Titel (für Top/Flop)"""
    verknuepft = items.merge(
        orders[["ebay_order_id", "net_profit"]], on="ebay_order_id", how="left"
    )
    tabelle = verknuepft.groupby("title").agg(
        verkaeufe=("quantity", "sum"),
        gewinn=("net_profit", "sum"),
    )
    tabelle["gewinn"] = tabelle["gewinn"].round(2)
    return tabelle.reset_index()


def export_for_powerbi(engine: Engine, ordner: Path = EXPORT_ORDNER) -> pd.DataFrame:
    """Liest die Datenbank und schreibt CSVs für Power BI"""
    ordner.mkdir(parents=True, exist_ok=True)

    orders = pd.read_sql_table("orders", engine)
    items = pd.read_sql_table("order_items", engine)
    expenses = pd.read_sql_table("account_expenses", engine)

    kostenstruktur = build_kostenstruktur(orders, expenses)

    orders.to_csv(ordner / "orders.csv", index=False)
    expenses.to_csv(ordner / "account_expenses.csv", index=False)
    kostenstruktur.to_csv(ordner / "kostenstruktur.csv", index=False)
    build_artikel_gewinn(orders, items).to_csv(ordner / "artikel_gewinn.csv", index=False)

    return kostenstruktur