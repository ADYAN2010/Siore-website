# utils.py
from flask import session
from models import Product

def cart_items_with_products():
    """Return items in cart with product details + total price"""
    cart = session.get("cart", {})
    items = []
    total = 0
    for product_id, item in cart.items():
        product = Product.query.get(int(product_id))
        if product:
            line_total = item["quantity"] * product.price
            items.append({
                "product": product,
                "quantity": item["quantity"],
                "plan_name": item.get("plan_name"),
                "line_total": line_total
            })
            total += line_total
    return items, total

def save_cart(cart):
    """Save cart to session"""
    session["cart"] = cart
    session.modified = True
