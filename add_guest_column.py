# add_guest_column.py
from app import db
from sqlalchemy import inspect

inspector = inspect(db.engine)

if 'guest_id' not in [col['name'] for col in inspector.get_columns('orders')]:
    try:
        db.engine.execute("ALTER TABLE orders ADD COLUMN guest_id VARCHAR(36) NULL;")
        print("guest_id column added ✅")
    except Exception as e:
        print("Error adding guest_id column:", e)
else:
    print("guest_id column already exists, skipping ✅")
