"""store an embedding for each chunk

Chunks keep a normalised vector of their text and the model that made it,
for hybrid (meaning + keyword) search. Stored as JSON so it works on any
PostgreSQL and in tests; pgvector would only pay off when searching across
many documents at once.

Revision ID: 9f1390d0fe9f
Revises: 85bcba8e4baa
Create Date: 2026-11-26 22:22:13.455703

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '9f1390d0fe9f'
down_revision: Union[str, Sequence[str], None] = '85bcba8e4baa'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")
    op.add_column("document_chunks", sa.Column("embedding", json_type, nullable=True))
    op.add_column("document_chunks", sa.Column("embedding_model", sa.String(length=200), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("document_chunks") as batch:
        batch.drop_column("embedding_model")
        batch.drop_column("embedding")
