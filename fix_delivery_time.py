# fix_delivery_time.py
from app import app, db
from models import Product

with app.app_context():
    products = Product.query.all()
    for p in products:
        # Update only old ones
        if p.delivery_time == "Instant Delivery" or not p.delivery_time:
            p.delivery_time = "0 - 300 MINS"
    db.session.commit()

    print(f"✅ Updated {len(products)} products with delivery_time = '0 - 300 MINS'")
