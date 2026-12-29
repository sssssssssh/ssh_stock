"""Add stock_fina_indicator PIT quarterly financial indicator table.

Revision ID: 0060_stock_fina_indicator
Revises: 0059_publication_row_retention
Create Date: 2026-12-29
"""

import sqlalchemy as sa
from alembic import op

revision = "0060_stock_fina_indicator"
down_revision = "0059_publication_row_retention"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "stock_fina_indicator",
        sa.Column("ts_code", sa.String(length=16), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("ann_date", sa.Date(), nullable=False),
        sa.Column("roe", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("roe_dt", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("netprofit_yoy", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("or_yoy", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("debt_to_assets", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("ocfps", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("grossprofit_margin", sa.Numeric(precision=18, scale=4), nullable=True),
        sa.Column("profit_dedt", sa.Numeric(precision=20, scale=4), nullable=True),
        sa.Column(
            "source_updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint(
            "ts_code",
            "end_date",
            "ann_date",
            name="pk_stock_fina_indicator",
        ),
    )
    op.create_index(
        "idx_stock_fina_indicator_pit",
        "stock_fina_indicator",
        ["ts_code", "ann_date", "end_date"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("idx_stock_fina_indicator_pit", table_name="stock_fina_indicator")
    op.drop_table("stock_fina_indicator")
