"""Portable SQL persistence; SQLite by default, PostgreSQL via DATABASE_URL."""
import os
from sqlalchemy import event, create_engine, MetaData, Table, Column, String, Float, Text, select, delete, insert

metadata = MetaData()
orders = Table('work_orders', metadata,
    Column('id', String(80), primary_key=True),
    Column('property_id', String(80), nullable=False, index=True),
    Column('category', String(30), nullable=False),
    Column('priority', String(10), nullable=False),
    Column('status', String(10), nullable=False),
    Column('created_at', Text, nullable=False),
    Column('closed_at', Text), Column('cost', Float, nullable=False))

def make_engine(url: str | None = None):
    engine=create_engine(url or os.getenv('DATABASE_URL', 'sqlite:///propertyops.db'),pool_pre_ping=True)
    if engine.dialect.name=='sqlite':
        @event.listens_for(engine,'connect')
        def enable_foreign_keys(connection, _):
            connection.execute('PRAGMA foreign_keys=ON')
    return engine

def initialize(engine):
    metadata.create_all(engine)

def replace_snapshot(engine, rows: list[dict]) -> None:
    # Delete and insert in one transaction: a failed write rolls back both.
    with engine.begin() as connection:
        connection.execute(delete(orders))
        if rows:
            connection.execute(insert(orders), rows)

def read_orders(engine, property_id: str | None = None) -> list[dict]:
    statement = select(orders).order_by(orders.c.id)
    if property_id is not None:
        statement = statement.where(orders.c.property_id == property_id)
    with engine.connect() as connection:
        return [dict(row) for row in connection.execute(statement).mappings()]
