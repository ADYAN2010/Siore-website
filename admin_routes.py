from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Order, Product  # make sure this imports correctly

admin_bp = Blueprint('admin_bp', __name__, template_folder='templates/admin')


# --- Admin Dashboard ---
@admin_bp.route("/dashboard")
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash("Access denied", "error")
        return redirect(url_for("index"))

    stats = {
        "users": User.query.count(),
        "products": Product.query.count(),
        "orders": Order.query.count()
    }

    latest_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    orders_with_owner = []
    for o in latest_orders:
        user = User.query.get(o.user_id)
        owner_name = user.name if user else "Guest"
        orders_with_owner.append((o, owner_name))

    return render_template("dashboard.html", stats=stats, latest_orders=orders_with_owner)


# --- Mark Order as Completed ---
@admin_bp.route("/order_complete/<int:order_id>", methods=["POST"])
@login_required
def admin_order_complete(order_id):
    if not current_user.is_admin:
        flash("Access denied", "error")
        return redirect(url_for("index"))

    order = Order.query.get_or_404(order_id)
    order.status = "Completed"
    db.session.commit()
    flash(f"Order #{order.id} marked as Completed ✅", "success")
    return redirect(request.referrer or url_for("admin_bp.admin_dashboard"))


# --- Optional: Admin View of Orders ---
@admin_bp.route("/orders")
@login_required
def admin_orders():
    if not current_user.is_admin:
        flash("Access denied", "error")
        return redirect(url_for("index"))

    all_orders = Order.query.order_by(Order.created_at.desc()).all()
    orders_with_owner = []
    for o in all_orders:
        user = User.query.get(o.user_id)
        owner_name = user.name if user else "Guest"
        orders_with_owner.append((o, owner_name))

    return render_template("orders.html", orders=orders_with_owner)


# --- Admin Order Detail Page ---
@admin_bp.route("/orders/<int:order_id>")
@login_required
def admin_order_detail(order_id):
    if not current_user.is_admin:
        flash("Access denied", "error")
        return redirect(url_for("index"))

    order = Order.query.get_or_404(order_id)
    return render_template("order_detail.html", order=order)
