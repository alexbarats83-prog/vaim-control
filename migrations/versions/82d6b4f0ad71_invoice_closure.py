"""Add the invoice closure stage and its role.

Revision ID: 82d6b4f0ad71
Revises: 67815456ee71
"""

import sqlalchemy as sa
from alembic import op

revision = "82d6b4f0ad71"
down_revision = "67815456ee71"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("invoices", sa.Column("closed_at", sa.DateTime(timezone=True)))
    roles = sa.table("roles", sa.column("id", sa.String))
    op.bulk_insert(roles, [{"id": "closer"}])


def downgrade():
    user_roles = sa.table("user_roles", sa.column("role_id", sa.String))
    roles = sa.table("roles", sa.column("id", sa.String))
    op.execute(user_roles.delete().where(user_roles.c.role_id == "closer"))
    op.execute(roles.delete().where(roles.c.id == "closer"))
    op.drop_column("invoices", "closed_at")
