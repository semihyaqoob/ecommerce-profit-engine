from datetime import datetime, timezone
from sqlalchemy import String, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# Eine Basisklasse bauen, von der dann alle Tabellen erben. DeclarativeBase sorgt für Python -> SQL
class Base(DeclarativeBase):
    pass


class ImportBatch(Base):
    """Die erste Tabelle bauen, welche alle imports in das engine speichert"""

    __tablename__ = "import_batches"

    batch_id: Mapped[int] = mapped_column(primary_key=True)
    source_type: Mapped[str] = mapped_column(String(50))
    file_name: Mapped[str] = mapped_column(String(200))
    imported_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    rows_processed: Mapped[int] = mapped_column(Integer)
    rows_inserted: Mapped[int] = mapped_column(Integer)
    rows_updated: Mapped[int] = mapped_column(Integer)
