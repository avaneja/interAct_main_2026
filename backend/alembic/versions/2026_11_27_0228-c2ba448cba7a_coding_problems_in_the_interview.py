"""coding problems in the interview

A question can be a coding problem from the bank (questions.coding_problem_id), and its answer keeps
the code and which hidden tests it passed (answers.code_json). The question type gains CODING.

Revision ID: c2ba448cba7a
Revises: 9f1390d0fe9f
Create Date: 2026-11-27 02:28:04.324606

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'c2ba448cba7a'
down_revision: Union[str, Sequence[str], None] = '9f1390d0fe9f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

OLD_TYPES = ("DIRECT", "CONCEPTUAL", "CASE_BASED", "SCENARIO_BASED", "APPLICATION", "MIXED")
NEW_TYPES = OLD_TYPES[:-1] + ("CODING", "MIXED")


def _types_check(types: tuple[str, ...]) -> str:
    return "type IN (" + ", ".join(f"'{t}'" for t in types) + ")"


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('answers', sa.Column('code_json', sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), 'postgresql'), nullable=True))
    with op.batch_alter_table('questions') as batch:
        batch.add_column(sa.Column('coding_problem_id', sa.String(length=64), nullable=True))
        batch.drop_constraint(op.f('ck_questions_questiontype'), type_='check')
        batch.create_check_constraint(op.f('ck_questions_questiontype'), _types_check(NEW_TYPES))


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DELETE FROM questions WHERE type = 'CODING'")
    with op.batch_alter_table('questions') as batch:
        batch.drop_constraint(op.f('ck_questions_questiontype'), type_='check')
        batch.create_check_constraint(op.f('ck_questions_questiontype'), _types_check(OLD_TYPES))
        batch.drop_column('coding_problem_id')
    op.drop_column('answers', 'code_json')
