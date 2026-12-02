"""Record authenticated principal on subsequent module saves."""
from alembic import op
import sqlalchemy as sa
revision="0003"
down_revision="0002"
branch_labels=None
depends_on=None

def upgrade():
    if "actor" not in {c["name"] for c in sa.inspect(op.get_bind()).get_columns("module_audit")}:
        op.add_column("module_audit",sa.Column("actor",sa.String(80),nullable=True))

def downgrade():
    raise RuntimeError("Audit identity retention requires explicit review.")
