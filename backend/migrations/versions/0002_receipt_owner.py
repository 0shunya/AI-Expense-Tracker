"""receipts belong to a signed-in user: owner_id, with content hash and idempotency key unique per owner.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-12 22:30:00
"""
from alembic import op
import sqlalchemy as sa

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # '' = no sign-in (local use). Existing receipts keep it, so signed-in users start with an empty account.
    op.add_column('receipts', sa.Column('owner_id', sa.String(length=64), nullable=False, server_default=''))
    op.execute("ALTER TABLE receipts DROP CONSTRAINT IF EXISTS receipts_sha256_key")
    op.execute("ALTER TABLE receipts DROP CONSTRAINT IF EXISTS receipts_idempotency_key_key")
    op.create_unique_constraint('uq_receipts_owner_sha256', 'receipts', ['owner_id', 'sha256'])
    op.create_unique_constraint('uq_receipts_owner_idempotency', 'receipts', ['owner_id', 'idempotency_key'])
    op.create_index('ix_receipts_owner_created', 'receipts', ['owner_id', 'created_at'])


def downgrade() -> None:
    op.drop_index('ix_receipts_owner_created', table_name='receipts')
    op.drop_constraint('uq_receipts_owner_idempotency', 'receipts', type_='unique')
    op.drop_constraint('uq_receipts_owner_sha256', 'receipts', type_='unique')
    op.create_unique_constraint('receipts_idempotency_key_key', 'receipts', ['idempotency_key'])
    op.create_unique_constraint('receipts_sha256_key', 'receipts', ['sha256'])
    op.drop_column('receipts', 'owner_id')
