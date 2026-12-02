"""Baseline the pre-Alembic prototype schema without replacing existing rows."""
from alembic import op
import sqlalchemy as sa
revision="0001"
down_revision=None
branch_labels=None
depends_on=None

def upgrade():
    bind=op.get_bind()
    existing=set(sa.inspect(bind).get_table_names())
    tables={
        "work_orders":[sa.Column("id",sa.String(80),primary_key=True),sa.Column("property_id",sa.String(80),nullable=False),sa.Column("category",sa.String(30),nullable=False),sa.Column("priority",sa.String(10),nullable=False),sa.Column("status",sa.String(10),nullable=False),sa.Column("created_at",sa.Text(),nullable=False),sa.Column("closed_at",sa.Text()),sa.Column("cost",sa.Float(),nullable=False)],
        "work_order_details":[sa.Column("order_id",sa.String(80),primary_key=True),sa.Column("payload",sa.Text(),nullable=False)],
        "maintenance_history":[sa.Column("id",sa.String(80),primary_key=True),sa.Column("order_id",sa.String(80),nullable=False),sa.Column("timestamp",sa.String(40),nullable=False),sa.Column("action",sa.String(30),nullable=False),sa.Column("payload",sa.Text(),nullable=False)],
        "technician_profiles":[sa.Column("name",sa.String(80),primary_key=True),sa.Column("payload",sa.Text(),nullable=False)],
        "module_snapshots":[sa.Column("name",sa.String(30),primary_key=True),sa.Column("revision",sa.Integer(),nullable=False),sa.Column("payload",sa.JSON(),nullable=False)]
    }
    for name,columns in tables.items():
        if name not in existing: op.create_table(name,*columns)
    if not any(i["name"]=="ix_work_orders_property_id" for i in sa.inspect(bind).get_indexes("work_orders")):
        op.create_index("ix_work_orders_property_id","work_orders",["property_id"])

def downgrade():
    raise RuntimeError("Baseline downgrade is intentionally disabled to preserve existing records.")
