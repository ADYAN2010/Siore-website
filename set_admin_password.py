from werkzeug.security import generate_password_hash
from app import app, db, User  # import your app object too

with app.app_context():  # <- this gives access to the database
    admin = User.query.filter_by(email="admin@volarithm.com").first()
    
    if admin:
        admin.password_hash = generate_password_hash("admin")
        db.session.commit()
        print("Admin password set to 'admin' ✅")
    else:
        print("Admin user not found")




