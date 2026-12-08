from datetime import UTC, datetime

from sqlalchemy import UniqueConstraint
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Document(Base):
    __tablename__ = "documents"
    id: Mapped[str] = mapped_column(primary_key=True)
    filename: Mapped[str]
    strategy: Mapped[str]
    chunk_count: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC))


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (UniqueConstraint("date", "time"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str]
    name: Mapped[str]
    email: Mapped[str]
    date: Mapped[str]
    time: Mapped[str]


Sessions = async_sessionmaker[AsyncSession]
