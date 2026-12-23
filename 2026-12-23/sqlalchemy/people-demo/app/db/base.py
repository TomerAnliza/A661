# app/db/base.py
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
    # Python type on the left, database type on the right:
    # price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    # name: Mapped[str] = mapped_column(String(50))  # VARCHAR(50)
