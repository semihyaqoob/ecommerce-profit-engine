import pandas as pd
from src.ecomsniper_parser import combine_exports


def test_combine_exports():
    alt = pd.DataFrame({
        "Ebay Order Id#": ["A", "B"],
        "Grand Total": ["10.00", "20.00"]
    })

    neu = pd.DataFrame({
        "Ebay Order Id#": ["B", "C"],
        "Grand Total": ["27.00", "30.00"]
    })

    ergebnis = combine_exports([alt, neu])

    assert len(ergebnis) == 3
    assert ergebnis[ergebnis["Ebay Order Id#"] == "B"]["Grand Total"].iloc[0] == "27.00"
