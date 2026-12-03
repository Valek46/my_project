"""Add the books schema.

Revision ID: a47fb6310d2e
Revises: ee9e54f3843a
"""

from alembic import op
import sqlalchemy as sa

revision = "a47fb6310d2e"
down_revision = "ee9e54f3843a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "books",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String, nullable=False),
        sa.Column("author", sa.String, nullable=False),
        sa.Column("year", sa.Integer, nullable=True),
        sa.Column("description", sa.String, nullable=True),
    )
    op.create_index("ix_books_id", "books", ["id"])


def downgrade() -> None:
    op.drop_index("ix_books_id", table_name="books")
    op.drop_table("books")
