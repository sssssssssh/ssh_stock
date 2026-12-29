"""Point-in-time (PIT) quarterly financial indicator raw facts."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, Index, Numeric, PrimaryKeyConstraint, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class StockFinaIndicator(Base):
    __tablename__ = "stock_fina_indicator"
    __table_args__ = (
        PrimaryKeyConstraint("ts_code", "end_date", "ann_date", name="pk_stock_fina_indicator"),
        Index(
            "idx_stock_fina_indicator_pit",
            "ts_code",
            "ann_date",
            "end_date",
        ),
    )

    ts_code: Mapped[str] = mapped_column(String(16), nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    ann_date: Mapped[date] = mapped_column(Date, nullable=False)
    roe: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    roe_dt: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    netprofit_yoy: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    or_yoy: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    debt_to_assets: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    ocfps: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    grossprofit_margin: Mapped[Decimal | None] = mapped_column(Numeric(18, 4))
    profit_dedt: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    source_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
