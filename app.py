from flask import (Flask,render_template,request,redirect,url_for,flash,session)
from config import Config
from sqlalchemy import or_
from models.models import db, User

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

@app.route("/")
def home():

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    elif session.get("role") == "staff":
        return redirect(url_for("staff_dashboard"))

    elif session.get("role") == "user":
        return redirect(url_for("user_dashboard"))

    return render_template("home.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        phone_number = request.form["phone_number"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]
        role = request.form["role"]
        bio = request.form["bio"]

        # Password match check
        if password != confirm_password:
            flash("Passwords do not match")
            return redirect(url_for("register"))

        # Username check
        existing_username = User.query.filter_by(
            username=username
        ).first()

        if existing_username:
            flash("Username already exists")
            return redirect(url_for("register"))

        # Email check
        existing_email = User.query.filter_by(
            email=email
        ).first()

        if existing_email:
            flash("Email already registered")
            return redirect(url_for("register"))

        # Staff approval logic
        if role == "staff":
            approval_status = "Pending"
        else:
            approval_status = "Approved"

        # Create user
        new_user = User(
            username=username,
            email=email,
            phone_number=phone_number,
            password_hash=generate_password_hash(password),
            role=role,
            approval_status=approval_status,
            bio=bio
        )

        db.session.add(new_user)
        db.session.commit()

        if new_user.role == "staff":

            flash("Registration successful. Waiting for Admin approval.")
            return redirect(url_for("login"))

        session["user_id"] = new_user.id
        session["role"] = new_user.role
        session["username"] = new_user.username
        return redirect(url_for("user_dashboard"))
    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        login_input = request.form["login"]
        password = request.form["password"]

        user = User.query.filter(
            or_(
                User.username == login_input,
                User.email == login_input
            )
        ).first()

        if user is None:
            flash("Invalid username/email")
            return redirect(url_for("login"))

        if not check_password_hash(
            user.password_hash,
            password
        ):
            flash("Invalid password")
            return redirect(url_for("login"))

        if user.is_blacklisted:
            flash("Account has been blocked")
            return redirect(url_for("login"))

        if (
            user.role == "staff"
            and user.approval_status != "Approved"
        ):
            flash("Waiting for admin approval")
            return redirect(url_for("login"))

        session["user_id"] = user.id
        session["role"] = user.role
        session["username"] = user.username

        if user.role == "admin":
            return redirect(url_for("admin_dashboard"))

        elif user.role == "staff":
            return redirect(url_for("staff_dashboard"))

        elif user.role == "user":
            return redirect(url_for("user_dashboard"))

    return render_template("login.html")
@app.route("/admin/dashboard")
@app.route("/admin/dashboard")
def admin_dashboard():

    if session.get("role") != "admin":
        return redirect(url_for("login"))

    return render_template(
        "admin_dashboard.html",
        username=session.get("username")
    )
@app.route("/staff/dashboard")
def staff_dashboard():
    if session.get("role") != "staff":
        return redirect(url_for("login"))

    return render_template(
        "staff_dashboard.html",
        username=session.get("username")
    )
@app.route("/user/dashboard")
def user_dashboard():
    if session.get("role") != "user":
        return redirect(url_for("login"))

    return render_template(
        "user_dashboard.html",
        username=session.get("username")
    )
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))
if __name__ == "__main__":
    app.run(debug=True)