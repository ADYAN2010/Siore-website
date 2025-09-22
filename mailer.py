# mailer.py
from flask_mail import Mail, Message
from flask import render_template
from datetime import datetime, timedelta

# Mail object to be initialized in app.py
mail = Mail()

def send_order_email(app, customer_email, customer_name, plan):
    """
    Sends subscription confirmation email.
    plan: object with attributes -> name, price, duration_days
    """
    with app.app_context():
        order_id = int(datetime.now().timestamp())
        start_date = datetime.now()
        expiry_date = start_date + timedelta(days=plan.duration_days)
        delivery_time = "0–300 minutes"

        msg = Message(
            subject="THANKS FOR ORDERING.",
            recipients=[customer_email]
        )
        msg.html = render_template(
            "order_email.html",
            customer_name=customer_name,
            order_id=order_id,
            plan_name=plan.name,
            duration=f"{plan.duration_days} Days",
            price=plan.price,
            start_date=start_date.strftime("%Y-%m-%d"),
            expiry_date=expiry_date.strftime("%Y-%m-%d"),
            delivery_time=delivery_time,
            current_year=datetime.now().year
        )

        mail.send(msg)
        print(f"Email sent to {customer_email} for plan {plan.name}")
