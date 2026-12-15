from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import String, Integer, DateTime, Numeric, Boolean, ForeignKey, event, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session, relationship
from sqlalchemy.engine import Engine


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
    order_date: Mapped[datetime] = mapped_column(DateTime)
    account: Mapped[str | None] = mapped_column(String(50))
    ecomsniper_earnings: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    amazon_cost: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    ebay_gross_revenue: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    ebay_ad_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    ebay_fee_fixed: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    ebay_fee_variable: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    refund_net: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    ebay_net_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    net_profit: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    cashback: Mapped[bool] = mapped_column(Boolean, default=False)
    missing_cogs: Mapped[bool] = mapped_column(Boolean, default=False)
    voll_erstattet: Mapped[bool] = mapped_column(Boolean, default=False)
    last_batch_id: Mapped[int | None] = mapped_column(ForeignKey("import_batches.batch_id"))
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    # forward reference 

class OrderItem(Base):
    """Line-Item-Tabelle: eine Zeile pro Artikel einer Bestellung"""

    __tablename__ = "order_items"

    item_id: Mapped[int] = mapped_column(primary_key=True)
    ebay_order_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("orders.ebay_order_id", ondelete="CASCADE"), index=True)
    ebay_item_number: Mapped[str | None] = mapped_column(String(50))
    sku: Mapped[str | None] = mapped_column(String(50))
    title: Mapped[str] = mapped_column(String(150))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    item_gross_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    order: Mapped["Order"] = relationship(back_populates="items")

class AccountExpense(Base):
    """Kontogebühren: eine Zeile pro Konto Gebühr die keiner Bestellung zugeordnet ist"""

    __tablename__ = "account_expenses"

    expense_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    expense_date: Mapped[datetime] = mapped_column(DateTime)
    expense_type: Mapped[str] = mapped_column(String(50))
    description: Mapped[str | None] = mapped_column(String(200))
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def init_db(db_url: str = "sqlite:///data/ecommerce.db") -> Engine:
    """Verbindung zur Datenbank und Tabellen anlegen"""

    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    return engine