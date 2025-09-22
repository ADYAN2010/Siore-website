import os
from decimal import Decimal
from datetime import datetime
from collections import defaultdict
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# --- Flask Imports ---
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, send_from_directory, abort
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, login_user, login_required,
    current_user, logout_user, UserMixin
)
from flask_mail import Mail, Message

# --- Configuration ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# --- Models ---
from models import db, User, Product, Order, OrderItem

# --- Initialize Flask App ---
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:Aa%40123456%23@localhost/shopdb"

# --- Email Configuration ---
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'volarithmmart@gmail.com'       # Your Gmail
app.config['MAIL_PASSWORD'] = 'nqzh szzh nmfi etbc'    # App password
app.config['MAIL_DEFAULT_SENDER'] = ('OTT Platform', 'your_email@gmail.com')

# --- Initialize Extensions ---
db.init_app(app)
mail = Mail(app)

# --- Login Manager ---
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Flask-Migrate ---
from flask_migrate import Migrate
migrate = Migrate(app, db)

# --- Register Blueprints ---
from plan_routes import plan_bp
app.register_blueprint(plan_bp)

from admin_routes import admin_bp
app.register_blueprint(admin_bp, url_prefix="/admin")

# --- Helper Functions ---
def get_cart():
    return session.get("cart", {})

def save_cart(cart):
    session["cart"] = cart
    session.modified = True

def cart_items_with_products():
    cart = get_cart()
    items = []
    total = Decimal("0.00")

    product_ids = []
    for key in cart.keys():
        pid = key.split(":")[0]
        if pid.isdigit():
            product_ids.append(int(pid))

    products = Product.query.filter(Product.id.in_(product_ids)).all() if product_ids else []
    by_id = {p.id: p for p in products}

    for key, data in cart.items():
        pid_str, variant = key.split(":", 1) if ":" in key else (key, "default")
        pid = int(pid_str)
        p = by_id.get(pid)
        if not p:
            continue

        qty = int(data["qty"]) if isinstance(data, dict) else int(data)
        price = Decimal(str(data["price"])) if isinstance(data, dict) else Decimal(str(p.price))
        line_total = price * qty

        items.append({
            "product": p,
            "variant": variant,
            "price": price,
            "quantity": qty,
            "line_total": line_total
        })
        total += line_total

    return items, total

# --- Admin Authorization ---
def admin_required():
    if not current_user.is_authenticated or not getattr(current_user, "is_admin", False):
        abort(403)

# --- Initialize Database ---
with app.app_context():
    db.create_all()


# --- routes: public ---
@app.route("/", methods=["GET"])
def index():
    search_query = request.args.get("q", "")

    if search_query:
        products = Product.query.filter(
            Product.title.ilike(f"%{search_query}%") |
            Product.category.ilike(f"%{search_query}%")
        ).all()
    else:
        products = Product.query.all()

    # Group products by category
    from collections import defaultdict
    category_products = defaultdict(list)
    for p in products:
        cat = p.category if p.category else "Uncategorized"
        category_products[cat].append(p)

    return render_template(
        "index.html",
        category_products=category_products,
        q=search_query
    )



import json
from urllib.parse import urlparse
from flask import url_for, render_template

@app.route('/product/<int:pid>')
def product_detail(pid):
    product = Product.query.get_or_404(pid)

    # ✅ Convert plans if stored as JSON string (expect list of dicts)
    plans = []
    if product.plans:
        if isinstance(product.plans, str):
            try:
                plans = json.loads(product.plans)  # string → list of dicts
            except Exception:
                plans = []
        elif isinstance(product.plans, list):
            plans = product.plans
        elif isinstance(product.plans, dict):
            # if somehow stored as dict, wrap in a list
            plans = [product.plans]

    # ✅ Detect if image is external URL or local file
    is_external_image = False
    image_url = None
    if product.image_filename:
        parsed = urlparse(product.image_filename)
        if parsed.scheme in ["http", "https"]:
            is_external_image = True
            image_url = product.image_filename
        else:
            # local static file
            image_url = url_for('static', filename=f'uploads/{product.image_filename}')

    return render_template(
        "product_detail.html",
        product=product,
        plans=plans,  # always a list; loop directly in Jinja
        is_external_image=is_external_image,
        image_url=image_url
    )




# --- auth ---
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name","").strip()
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        if not name or not email or not password:
            flash("fill all fields", "error")
            return redirect(url_for("register"))
        if User.query.filter_by(email=email).first():
            flash("email already used", "error")
            return redirect(url_for("register"))
        u = User(username=name, email=email)
        u.set_password(password)
        # make the very first user admin (optional)
        if User.query.count() == 0:
            u.is_admin = True
        db.session.add(u)
        db.session.commit()
        flash("account created. log in now.", "success")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        u = User.query.filter_by(email=email).first()
        if u and u.check_password(password):
            login_user(u)
            flash("logged in", "success")
            return redirect(url_for("index"))
        flash("invalid creds", "error")
        return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("logged out", "success")
    return redirect(url_for("index"))

# --- cart ---
from flask import session, request, redirect, url_for, render_template, flash

@app.route("/cart")
def cart_view():
    items, total = cart_items_with_products()
    return render_template("cart.html", items=items, total=total)


@app.route("/cart/add/<int:pid>", methods=["POST"])
def cart_add(pid):
    p = Product.query.get_or_404(pid)

    # Match your form fields exactly
    qty = int(request.form.get("qty", 1))
    variant = request.form.get("variant") or "default"

    # Ensure qty is valid
    if qty < 1:
        qty = 1
    if qty > p.stock:
        flash("Not enough stock", "error")
        return redirect(url_for("product_detail", pid=pid))

    # Use plan price directly if sent from form
    try:
        price = float(request.form.get("price"))
    except (TypeError, ValueError):
        price = float(p.price)

    cart = get_cart()
    key = f"{pid}:{variant}"

    if key in cart:
        cart[key]["qty"] += qty
    else:
        cart[key] = {"qty": qty, "price": price, "variant": variant}

    save_cart(cart)
    flash("Added to cart", "success")
    return redirect(url_for("cart_view"))


@app.route("/cart/update", methods=["POST"])
def cart_update():
    cart = get_cart()
    new_cart = {}

    for key, value in request.form.items():
        if key.startswith("qty_"):
            _, pid, variant = key.split("_", 2)
            qty = max(0, int(value))

            cart_key = f"{pid}:{variant}"
            if qty > 0 and cart_key in cart:
                new_cart[cart_key] = {
                    "qty": qty,
                    "price": cart[cart_key]["price"],
                    "variant": cart[cart_key]["variant"]
                }

    save_cart(new_cart)
    flash("Cart updated", "success")
    return redirect(url_for("cart_view"))


@app.route("/cart/clear")
def cart_clear():
    save_cart({})
    flash("Cart cleared", "success")
    return redirect(url_for("cart_view"))

# --- checkout + orders ---
from flask import render_template, request, redirect, url_for, flash
import re
from datetime import datetime

# --- checkout route ---
@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items, total = cart_items_with_products()
    if not items:
        flash("Cart is empty", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        payment_method = "Bkash"
        transaction_id = request.form.get("transaction_id", "").strip()

        # --- Validation ---
        if not full_name or not email or not phone or not transaction_id:
            flash("Please fill all required fields", "error")
            return redirect(url_for("checkout"))

        # Email validation (regex)
        email_pattern = r'^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$'
        if not re.match(email_pattern, email):
            flash("Please enter a valid email address", "error")
            return redirect(url_for("checkout"))

        # Phone validation (digits only)
        if not phone.isdigit():
            flash("Phone number must contain digits only", "error")
            return redirect(url_for("checkout"))

        # Stock check
        for it in items:
            if it["quantity"] > it["product"].stock:
                flash(f'Not enough stock for "{it["product"].title}"', "error")
                return redirect(url_for("cart_view"))

        # Create order
        order = Order(
            user_id=current_user.id if current_user.is_authenticated else None,
            guest_id=None if current_user.is_authenticated else f"guest-{datetime.utcnow().timestamp()}",
            full_name=full_name,
            email=email,
            phone=phone,
            total=total,
            payment_method=payment_method,
            transaction_id=transaction_id,
            status="Pending"
        )
        db.session.add(order)
        db.session.flush()  # get order.id

        # Add order items and reduce stock
        for it in items:
            p = it["product"]
            qty = it["quantity"]
            oi = OrderItem(
                order_id=order.id,
                product_id=p.id,
                title=p.title,
                price=p.price,
                quantity=qty
            )
            db.session.add(oi)
            p.stock -= qty

        db.session.commit()
        save_cart({})

        flash("Order placed ✅", "success")
        return redirect(url_for("orders"))

    return render_template("checkout.html", items=items, total=total)



@app.route("/orders")
@login_required
def orders():
    my_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("orders.html", orders=my_orders)

# --- admin ---
@app.route("/admin")
@login_required
def admin_dashboard():
    admin_required()
    
    # Count users, products, orders
    stats = {
        "users": User.query.count(),
        "products": Product.query.count(),
        "orders": Order.query.count()  # total orders including users & guests
    }

    # Latest orders
    latest_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    
    # Optional: show guest info alongside user info
    orders_with_owner = []
    for o in latest_orders:
        if o.user_id:
            owner = User.query.get(o.user_id).username
        else:
            owner = f"Guest ({o.guest_id})"
        orders_with_owner.append((o, owner))

    return render_template("admin/dashboard.html", stats=stats, latest_orders=orders_with_owner)

@app.route("/admin/products")
@login_required
def admin_products():
    q = request.args.get("q", "")
    category = request.args.get("category")

    query = Product.query

    if q:
        query = query.filter(Product.title.ilike(f"%{q}%"))
    if category:
        query = query.filter_by(category=category)

    products = query.all()
    return render_template("admin/products.html", products=products)

@app.route("/admin/products/new", methods=["GET","POST"])
@login_required
def admin_product_new():
    admin_required()
    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            price = Decimal(request.form.get("price", "0").strip() or "0")
            stock = int(request.form.get("stock", "0").strip() or "0")
            category = request.form.get("category", "").strip()
            image = request.files.get("image")

            filename = None
            if image and image.filename:
                filename = secure_filename(image.filename)
                image.save(os.path.join(UPLOAD_DIR, filename))

            p = Product(
                title=title,
                description=description,
                price=price,
                stock=stock,
                image_filename=filename,
                category=category
            )
            db.session.add(p)
            db.session.commit()
            flash("product created", "success")
            return redirect(url_for("admin_products"))

        except Exception as e:
            flash(f"Error creating product: {str(e)}", "error")
            return redirect(url_for("admin_product_new"))

    # Always return something for GET requests
    return render_template("admin/product_form.html", p=None)


@app.route("/admin/products/<int:pid>/edit", methods=["GET","POST"])
@login_required
def admin_product_edit(pid):
    admin_required()
    p = Product.query.get_or_404(pid)
    if request.method == "POST":
        p.title = request.form.get("title","").strip()
        p.description = request.form.get("description","").strip()
        p.price = Decimal(request.form.get("price","0").strip() or "0")
        p.stock = int(request.form.get("stock","0").strip() or "0")
        image = request.files.get("image")
        if image and image.filename:
            filename = secure_filename(image.filename)
            image.save(os.path.join(UPLOAD_DIR, filename))
            p.image_filename = filename
        db.session.commit()
        flash("product updated", "success")
        return redirect(url_for("admin_products"))
    return render_template("admin/product_form.html", p=p)

@app.route("/admin/products/<int:pid>/delete", methods=["POST"])
@login_required
def admin_product_delete(pid):
    admin_required()
    p = Product.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash("product deleted", "success")
    return redirect(url_for("admin_products"))

    # --- admin stock page ---
@app.route("/admin/products/<int:pid>/stock", methods=["GET","POST"])
@login_required
def admin_stock(pid):
    admin_required()
    p = Product.query.get_or_404(pid)

    if request.method == "POST":
        try:
            new_stock = int(request.form.get("stock", p.stock))
            p.stock = new_stock
            db.session.commit()
            flash("Stock updated successfully!", "success")
            return redirect(url_for("admin_stock", pid=p.id))
        except:
            flash("Failed to update stock", "error")

    return render_template("admin/stock.html", p=p)

# ✅ Admin order detail route
@app.route("/admin/orders/<int:order_id>")
@login_required
def admin_order_detail(order_id):
    admin_required()  # make sure only admins can access
    order = Order.query.get_or_404(order_id)  # fetch from DB
    return render_template("order_detail.html", order=order)
 

# static upload serve (optional explicit)
@app.route("/uploads/<path:fname>")
def uploads(fname):
    return send_from_directory(UPLOAD_DIR, fname)

# --- bootstrap ---
if __name__ == "__main__":
    app.run(debug=True)