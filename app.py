from flask import Flask
from config import Config

from models.models import db, User

from werkzeug.security import generate_password_hash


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
            is_blacklisted=False
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin created successfully.")

    else:
        print("Admin already exists.")


with app.app_context():

    db.create_all()

    create_admin()


@app.route("/")
def home():
    return "Trekking Management Application"


if __name__ == "__main__":
    app.run(debug=True)