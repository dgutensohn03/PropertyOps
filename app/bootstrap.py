"""Explicit demo initialization; refuse to replace existing work orders."""
from app.db import make_engine, initialize, orders
from app.seed import generate
from app.etl import transform
from sqlalchemy import select, insert

def seed_empty(engine):
    initialize(engine)
    with engine.begin() as conn:
        if conn.execute(select(orders.c.id).limit(1)).first():
            return 0
        rows=transform(generate())
        conn.execute(insert(orders),rows)
        return len(rows)

if __name__=="__main__":
    print(f"Inserted {seed_empty(make_engine())} fictional work orders (existing records preserved).")
