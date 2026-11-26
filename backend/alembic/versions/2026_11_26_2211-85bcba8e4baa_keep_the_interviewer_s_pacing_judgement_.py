"""keep the interviewer's pacing judgement of each answer

In adaptive mode the interviewer judges each answer as strong, partial or
weak while reacting to it; the next question's difficulty follows those
judgements. Never shown to the candidate and never part of the score.

Revision ID: 85bcba8e4baa
Revises: 0677b33b138f
Create Date: 2026-11-26 22:11:32.981957

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '85bcba8e4baa'
down_revision: Union[str, Sequence[str], None] = '0677b33b138f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("answers") as batch:
        batch.add_column(sa.Column("assessment", sa.String(length=16), nullable=True))
        batch.create_check_constraint(
            op.f("ck_answers_assessment_known"), "assessment IS NULL OR assessment IN ('strong', 'partial', 'weak')"
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("answers") as batch:
        batch.drop_constraint(op.f("ck_answers_assessment_known"), type_="check")
        batch.drop_column("assessment")
