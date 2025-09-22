# models.py
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
import json

db = SQLAlchemy()  # initialized in app.py with db.init_app(app)


# --------- User Model ---------
class User(UserMixin, db.Model):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False, unique=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(50), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    orders = db.relationship("Order", backref="user", lazy=True)

    # Password helpers
    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

    def __repr__(self):
        return f"<User {self.username} ({'Admin' if self.is_admin else 'Customer'})>"


# --------- Product Model ---------
class Product(db.Model):
    __tablename__ = "products"
    __table_args__ = {"extend_existing": True}

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    image_filename = db.Column(db.String(255), nullable=True)
    category = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ✅ Delivery time for each product
    delivery_time = db.Column(db.String(100), default="0 - 300 MINS")

    # Optional subscription plans (stored as JSON string)
    plans = db.Column(db.Text, nullable=True)
    # Example: '{"1m": 220, "3m": 600, "6m": 1100}'

    # Relationships
    order_items = db.relationship("OrderItem", backref="product", lazy=True)

    def get_plans(self):
        """Return dict if stored as JSON string"""
        try:
            return json.loads(self.plans) if self.plans else {}
        except Exception:
            return {}

    def __repr__(self):
        return f"<Product {self.title} - ${self.price} - {self.delivery_time}>"


# --------- Order Model ---------
class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = {"extend_existing": True}

    id = db.Column(db.Integer, primary_key=True)

    # Customer info (user or guest)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    guest_id = db.Column(db.String(100), nullable=True)  # optional guest token

    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(50), nullable=False)

    # Payment
    total = db.Column(db.Float, nullable=False, default=0.0)
    payment_method = db.Column(db.String(50), nullable=False)  # e.g. COD, Card, bKash
    transaction_id = db.Column(db.String(255), nullable=True)

    # Status
    status = db.Column(db.String(50), default="Pending")  # Pending, Completed, etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Relationships
    items = db.relationship(
        "OrderItem", backref="order", lazy=True, cascade="all, delete-orphan"
    )

    # Aliases for template compatibility
    @property
    def customer_name(self):
        return self.full_name

    @property
    def customer_email(self):
        return self.email

    @property
    def customer_phone(self):
        return self.phone

    def __repr__(self):
        return f"<Order {self.id} - {self.full_name} - {self.status}>"


# --------- OrderItem Model ---------
class OrderItem(db.Model):
    __tablename__ = "order_items"
    __table_args__ = {"extend_existing": True}

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)

    # Snapshot of product details at purchase time
    title = db.Column(db.String(150), nullable=False)
    plan_name = db.Column(db.String(100), nullable=True)  # ✅ new: store chosen plan
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=1)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def subtotal(self):
        return self.price * self.quantity

    def __repr__(self):
        if self.plan_name:
            return f"<OrderItem {self.title} ({self.plan_name}) x{self.quantity}>"
        return f"<OrderItem {self.title} x{self.quantity}>"
