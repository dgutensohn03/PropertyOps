import os
from alembic import context
from sqlalchemy import create_engine, pool
from app.db import metadata
import app.operations
import app.module_store

config=context.config
url=os.getenv("DATABASE_URL",config.get_main_option("sqlalchemy.url"))
def run():
    if context.is_offline_mode():
        context.configure(url=url,target_metadata=metadata,literal_binds=True,dialect_opts={"paramstyle":"named"})
        with context.begin_transaction(): context.run_migrations()
    else:
        engine=create_engine(url,poolclass=pool.NullPool)
        with engine.connect() as connection:
            context.configure(connection=connection,target_metadata=metadata,compare_type=True)
            with context.begin_transaction(): context.run_migrations()
        engine.dispose()
run()
