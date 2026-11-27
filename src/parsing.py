from decimal import Decimal

def parse_german_decimal(value: str | None) -> Decimal | None:
    """Wandelt deutschen zahlentext in decimal um"""

    if value is None:
        return None

    cleaned = value.strip()
    if cleaned in("", "--"):
        return None
    cleaned = cleaned.replace(".", "")
    cleaned = cleaned.replace(",", ".")
    return Decimal(cleaned)



    