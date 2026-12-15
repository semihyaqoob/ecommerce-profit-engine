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
        "cashback": [False, False],
    }, index=["A", "C"])

    ergebnis = calculate_profit(ebay, ecom)


    assert len(ergebnis) == 2
    assert ergebnis.loc["A", "gewinn"] == Decimal("18.00")
    assert pd.isna(ergebnis.loc["B", "gewinn"])
    assert ergebnis.loc["B", "missing_cogs"] == True
    assert "C" not in ergebnis.index

def test_voll_erstattet():
    ebay = pd.DataFrame(
        {
            "netto": [Decimal("50.00"), Decimal("32.88"), Decimal("20.00")],
            "anzeigengebuehr": [Decimal("-2.00"), Decimal("0"), Decimal("0")],
            "rueckerstattung": [Decimal("0"), Decimal("-33.42"), Decimal("0")],
        },
        index=["A", "S", "F"],
    )
    ecom = pd.DataFrame(
        {
            "cogs": [Decimal("30.00")],
            "missing_cogs": [False],
            "cashback": [False]
        },
        index=["A"],
    )

    ergebnis = calculate_profit(ebay, ecom)


    assert ergebnis.loc["A", "gewinn"] == Decimal("18.00")
    assert ergebnis.loc["S", "gewinn"] == Decimal("-0.54")
    assert pd.isna(ergebnis.loc["F", "gewinn"])
    assert ergebnis.loc["A", "voll_erstattet"] == False
    assert ergebnis.loc["S", "voll_erstattet"] == True
    assert ergebnis.loc["F", "voll_erstattet"] == False
    assert ergebnis.loc["S", "missing_cogs"] == False
    assert ergebnis.loc["F", "missing_cogs"] == True
    assert ergebnis.loc["S", "cashback"] == False
    assert ergebnis.loc["F", "cashback"] == False



