# plan_routes.py
from flask import Blueprint, request, render_template, redirect, url_for, session, abort
import json

plan_bp = Blueprint("plan_bp", __name__)

@plan_bp.route("/add_plan/<int:pid>", methods=["GET", "POST"])
def add_plan(pid):
    # Only admins can access
    if session.get("role") != "admin":
        abort(403)  # Forbidden

    if request.method == "POST":
        plan_name = request.form.get("plan_name").strip()
        plan_price = request.form.get("plan_price").strip()

        if not plan_name or not plan_price:
            return "Missing plan name or price", 400

        try:
            plan_price = float(plan_price)
            if plan_price < 0:
                raise ValueError
        except ValueError:
            return "Invalid plan price", 400

        # Load products database
        with open("database/products.json", "r+") as f:
            products = json.load(f)
            for product in products:
                if product["id"] == pid:
                    if "plans" not in product:
                        product["plans"] = []

                    # Check for duplicate plan names
                    if any(p[0].lower() == plan_name.lower() for p in product["plans"]):
                        return "Plan name already exists", 400

                    # Append new plan
                    product["plans"].append([plan_name, plan_price])
                    break
            else:
                return "Product not found", 404

            # Save updated JSON
            f.seek(0)
            json.dump(products, f, indent=2)
            f.truncate()

        # Redirect back to product detail page
        return redirect(url_for("product_detail", pid=pid))

    # GET → show form
    return render_template("add_plan.html", product_id=pid)
