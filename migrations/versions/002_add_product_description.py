"""add product description

Revision ID: 002_add_product_description
Revises: 001_create_products
Create Date: 2026-05-06
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "002_add_product_description"
down_revision: Union[str, None] = "001_create_products"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # The default is needed because the table already contains two rows.
    # It lets SQLite and other DBs fill existing rows while keeping NOT NULL.
    with op.batch_alter_table("products") as batch_op:
        batch_op.add_column(
            sa.Column(
                "description",
                sa.String(length=255),
                nullable=False,
                server_default="No description",
            )
        )


def downgrade() -> None:
    with op.batch_alter_table("products") as batch_op:
        batch_op.drop_column("description")
