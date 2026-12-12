import pandas as pd
from decimal import Decimal


def combine_exports(exports: list[pd.DataFrame]) -> pd.DataFrame:
    """Kombiniert mehrere Ecomsniper-exporttabellen zu einer Tabelle"""
    kombo = pd.concat(exports, ignore_index=True)
    kombo = kombo.drop_duplicates(subset="Ebay Order Id#", keep="last")

    return kombo