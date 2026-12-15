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

