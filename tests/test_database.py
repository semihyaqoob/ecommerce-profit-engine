from decimal import Decimal
import pandas as pd
from src.loader import nan_zu_none

def test_nan_zu_none():

    assert nan_zu_none(Decimal("5.00")) == Decimal("5.00")
    assert nan_zu_none(float("nan")) is None
    assert nan_zu_none(None) is None

