import json
from app import app, db
from models import Product

with app.app_context():
    products_with_plans = [
        {
            "title": "Netflix",
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 300},
                {"plan_name": "3 Month", "duration_months": 3, "price": 870},
                {"plan_name": "12 Month", "duration_months": 12, "price": 3300}
            ]
        },
        {
            "title": "Prime Video",  # DB spelling
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 99},
                {"plan_name": "3 Month", "duration_months": 3, "price": 300},
                {"plan_name": "12 Month", "duration_months": 12, "price": 1069}
            ]
        },
        {
            "title": "HULU",
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 300},
                {"plan_name": "3 Month", "duration_months": 3, "price": 900}
            ]
        },
        {
            "title": "Spotify Premium",
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 120},
                {"plan_name": "3 Month", "duration_months": 3, "price": 360}
            ]
        },
        {
            "title": "YouTube Premium",
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 100},
                {"plan_name": "3 Month", "duration_months": 3, "price": 280}
            ]
        },
        {
            "title": "Crunchyroll Mega",
            "plans": [
                {"plan_name": "1 Month", "duration_months": 1, "price": 250},
                {"plan_name": "12 Month", "duration_months": 12, "price": 2100}
            ]
        },
        {
            "title": "DISCORD NITRO 4M",
            "plans": [
                {"plan_name": "4 Month", "duration_months": 4, "price": 400}
            ]
        },
        {
            "title": "DISCORD NITRO 2M",
            "plans": [
                {"plan_name": "2 Month", "duration_months": 2, "price": 220}
            ]
        },
        {
            "title": "NITRO BOOST LINK",
            "plans": [
                {"plan_name": "1 Month Gift", "duration_months": 1, "price": 700}
            ]
        },
        {
            "title": "Minecraft",
            "plans": [
                {"plan_name": "Full Game", "duration_months": 0, "price": 1200}
            ]
        },
        {
            "title": "GTA V",
            "plans": [
                {"plan_name": "Full Game", "duration_months": 0, "price": 1499}
            ]
        },
        {
            "title": "VALORANT POINTS (VP) | MYS",
            "plans": [
                {"plan_name": "475 VP", "duration_months": 0, "price": 548},
                {"plan_name": "1000 VP", "duration_months": 0, "price": 1137},
                {"plan_name": "2050 VP", "duration_months": 0, "price": 2213},
                {"plan_name": "3650 VP", "duration_months": 0, "price": 3855},
                {"plan_name": "5350 VP", "duration_months": 0, "price": 5498},
                {"plan_name": "11000 VP", "duration_months": 0, "price": 11040}
            ]
        },
        {
            "title": "VALORANT POINTS (VP) | PHP",
            "plans": [
                {"plan_name": "475 VP", "duration_months": 0, "price": 500},
                {"plan_name": "1000 VP", "duration_months": 0, "price": 989},
                {"plan_name": "2050 VP", "duration_months": 0, "price": 1899},
                {"plan_name": "3650 VP", "duration_months": 0, "price": 3253},
                {"plan_name": "5350 VP", "duration_months": 0, "price": 4450},
                {"plan_name": "11000 VP", "duration_months": 0, "price": 9273}
            ]
        },
        {
            "title": "PUBG MOBILE | UNKNOWN CASH (UC)",
            "plans": [
                {"plan_name": "60 UC", "duration_months": 0, "price": 140},
                {"plan_name": "325 uc", "duration_months": 0, "price": 650},
                {"plan_name": "660 uc", "duration_months": 0, "price": 1400},
                {"plan_name": "1800 uc", "duration_months": 0, "price": 4000},
                {"plan_name": "3850 uc", "duration_months": 0, "price": 7900},
                {"plan_name": "8100 uc", "duration_months": 0, "price": 11800}
            ]
        }
    ]

    for item in products_with_plans:
        product = Product.query.filter_by(title=item["title"]).first()
        if product:
            product.plans = json.dumps(item["plans"])
            db.session.add(product)
            print(f"✅ Updated {item['title']} with plans")
        else:
            print(f"❌ Product not found: {item['title']}")

    db.session.commit()
    print("🎉 All plans updated successfully!")