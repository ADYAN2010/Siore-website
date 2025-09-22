# add_guest_orders.py
import uuid
from flask import session
from app import db
from models import Order  # make sure Order model includes guest_id column

def assign_guest():
    # 1️⃣ Ensure guest_id in session
    if "guest_id" not in session:
        session["guest_id"] = str(uuid.uuid4())
        print("New guest session created:", session["guest_id"])
    else:
        print("Using guest_id:", session["guest_id"])

    # 2️⃣ Assign guest_id to existing orders without a user
    orders_without_user = Order.query.filter_by(user_id=None, guest_id=None).all()
    for o in orders_without_user:
        o.guest_id = session["guest_id"]
    db.session.commit()
    print(f"{len(orders_without_user)} existing orders assigned to guest_id")
