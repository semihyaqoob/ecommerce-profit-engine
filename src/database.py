from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# Eine Basisklasse bauen, von der dann alle Tabellen erben. DeclarativeBase sorgt für Python -> SQL
class Base(DeclarativeBase):
    pass


# Die erste Tabelle bauen, welche alle imports in das engine speichert
class ImportBatch(Base):
    """Audit-Log: eine Zeile pro importierter Datei"""

    __tablename__ = "import_batches"

    batch_id: Mapped[int] = mapped_column(primary_key=True)
    source_type: Mapped[str] = mapped_column(String(50))
    file_name: Mapped[str] = mapped_column(String(200))
    imported_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    rows_processed: Mapped[int] = mapped_column(Integer)
    rows_inserted: Mapped[int] = mapped_column(Integer)
    rows_updated: Mapped[int] = mapped_column(Integer)


# Lagert die Bestellungen und deren Daten in sich
class Order(Base):
    """Header-Tabelle: eine Zeile pro eBay-Bestellung"""

    __tablename__ = "orders"

    ebay_order_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    amazon_order_id: Mapped[str | None] = mapped_column(String(50))
    order_date: Mapped[datetime] = mapped_column(DateTime)
    item_title: Mapped[str] = mapped_column(String(150))
    total_quantity: Mapped[int] = mapped_column(Integer, default=1)

