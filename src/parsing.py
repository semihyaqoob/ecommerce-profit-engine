from decimal import Decimal
from datetime import datetime
import pandas as pd

MONATE = {"jan": 1,
          "feb": 2,
          "mar": 3,
          "märz": 3,
          "apr": 4,
          "mai": 5,
          "may": 5,
          "juni": 6,
          "jun": 6,
          "juli": 7,
          "jul": 7,
          "aug": 8,
          "sept": 9,
          "sep": 9,
          "okt": 10,
          "oct": 10,
          "nov": 11,
          "dez": 12,
          "dec": 12 
          }

def parse_german_date(value: str) -> datetime:
    """Wandelt ein Datum wie '21. Jan. 2027' in ein datetime um."""

    tag, monat, jahr = value.split()
    tag = tag.strip(".")
    tag = int(tag)
    monat = monat.strip(".").lower()
    if monat not in MONATE:
        raise ValueError(f"Unbekannter Monat in '{value}'")
    else:
        monat = MONATE[monat]
    jahr = int(jahr)

    return datetime(jahr, monat, tag)


    




def parse_german_decimal(value: str | float | None) -> Decimal | None:
    """Wandelt deutschen zahlentext in decimal um"""

    if pd.isna(value):
        return None

    cleaned = value.strip()
    if cleaned in("", "--"):
        return None
    cleaned = cleaned.replace(".", "")
    cleaned = cleaned.replace(",", ".")
    return Decimal(cleaned)


def parse_decimal(betrag: str | float | None) -> Decimal | None:
    """Wandelt mit Punkt als Dezimaltrenner zahlentext in decimal um"""

    if pd.isna(betrag):
        return None

    cleaned = betrag.strip()

    if cleaned == "":
        return None

    return Decimal(cleaned)


    