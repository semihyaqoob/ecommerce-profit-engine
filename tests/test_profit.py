import pandas as pd
from decimal import Decimal
from src.profit import calculate_profit

def test_calculate_profit():
    ebay = pd.DataFrame({
        "netto": [Decimal("50.00"), Decimal("30.00")],
        "anzeigengebuehr": [Decimal("-2.00"), Decimal("0")],
        "rueckerstattung": [Decimal("0"), Decimal("0")],
    }, index=["A", "B"])

    ecom = pd.DataFrame({
        "cogs": [Decimal("30.00"), Decimal("9.99")],
        "missing_cogs": [False, False],
    }, index=["A", "C"])

    ergebnis = calculate_profit(ebay, ecom)


    assert len(ergebnis) == 2
    assert ergebnis.loc["A", "gewinn"] == Decimal("18.00")
    assert pd.isna(ergebnis.loc["B", "gewinn"])
    assert ergebnis.loc["B", "missing_cogs"] == True
    assert "C" not in ergebnis.index
