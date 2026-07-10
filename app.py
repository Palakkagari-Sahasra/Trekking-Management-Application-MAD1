from flask import (Flask,render_template,request,redirect,url_for,flash,session)
from config import Config
from sqlalchemy import or_
from models.models import db, User, Trek, Booking, TrekStaffAssignment

from werkzeug.security import (generate_password_hash,check_password_hash)


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


def create_admin():

    admin = User.query.filter_by(username="admin").first()

    if admin is None:

        admin = User(
            username="admin",
            email="admin123@gmail.com",
            password_hash=generate_password_hash("admin@123"),
            role="admin",
            approval_status="Approved",
            is_blacklisted=False,
            bio="System Administrator",
            phone_number=None
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin created successfully.")

    else:
        print("Admin already exists.")


with app.app_context():

    db.create_all()

    create_admin()

from routes.authentication import auth_bp
from routes.admin import admin_bp
from routes.staff import staff_bp
from routes.user import user_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)
app.register_blueprint(user_bp)
if __name__ == "__main__":
    app.run(debug=True)