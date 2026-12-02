"""Add revision-linked operational audit events and lookup indexes."""
from alembic import op
import sqlalchemy as sa
revision="0002"
down_revision="0001"
branch_labels=None
depends_on=None

def upgrade():
    bind=op.get_bind()
    if "module_audit" not in sa.inspect(bind).get_table_names():
        op.create_table("module_audit",sa.Column("id",sa.String(36),primary_key=True),sa.Column("module",sa.String(30),sa.ForeignKey("module_snapshots.name"),nullable=False),sa.Column("revision",sa.Integer(),nullable=False),sa.Column("timestamp",sa.String(40),nullable=False),sa.Column("changes",sa.JSON(),nullable=False),sa.UniqueConstraint("module","revision",name="uq_module_audit_revision"))
        op.create_index("ix_module_audit_module","module_audit",["module"])

def downgrade():
    raise RuntimeError("Audit downgrade requires an explicit retention and backup decision.")
