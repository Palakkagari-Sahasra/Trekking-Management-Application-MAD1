from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    flash,
    request
)

from models.models import Trek, Booking
from datetime import date
from models.models import db, User, Trek, Booking
user_bp = Blueprint("user", __name__)


@user_bp.route("/user/dashboard")
def user_dashboard():

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    location = request.args.get("location", "")
    difficulty = request.args.get("difficulty", "")

    query = Trek.query.filter_by(status="Open")

    if location:
        query = query.filter(Trek.location.ilike(f"%{location}%"))

    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    open_treks = query.all()

    bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        status="Booked"
    ).all()

    booked_treks = [booking.trek_id for booking in bookings]

    return render_template(
        "user_dashboard.html",
        treks=open_treks,
        booked_treks=booked_treks,
        location=location,
        difficulty=difficulty
    )
@user_bp.route("/user/book/<int:trek_id>")
def book_trek(trek_id):

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    trek = Trek.query.get_or_404(trek_id)

    # Only open treks can be booked
    if trek.status != "Open":
        flash("This trek is not open for booking.")
        return redirect(url_for("user.user_dashboard"))

    # Check available slots
    if trek.available_slots <= 0:
        flash("No slots available.")
        return redirect(url_for("user.user_dashboard"))

    # Prevent duplicate booking
    existing_booking = Booking.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek.id,
        status="Booked"
    ).first()

    if existing_booking:
        flash("You have already booked this trek.")
        return redirect(url_for("user.user_dashboard"))

    booking = Booking(
        user_id=session["user_id"],
        trek_id=trek.id,
        booking_date=date.today(),
        status="Booked"
    )

    db.session.add(booking)

    trek.available_slots -= 1

    db.session.commit()

    flash("Trek booked successfully.")

    return redirect(url_for("user.user_dashboard"))
@user_bp.route("/user/my-bookings")
def user_bookings():

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    bookings = Booking.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        "user_bookings.html",
        bookings=bookings
    )
@user_bp.route("/user/history")
def user_trekking_history():

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    completed_bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        status="Completed"
    ).all()

    return render_template(
        "user_trekking_history.html",
        bookings=completed_bookings
    )
@user_bp.route("/user/profile", methods=["GET", "POST"])
def user_profile():

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    user = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        user.phone_number = request.form["phone_number"]
        user.bio = request.form["bio"]

        db.session.commit()

        flash("Profile updated successfully.")

        return redirect(url_for("user.user_profile"))

    return render_template(
        "user_profile.html",
        user=user
    )
@user_bp.route("/user/cancel-booking/<int:booking_id>")
def cancel_booking(booking_id):

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != session["user_id"]:
        flash("Unauthorized access.")
        return redirect(url_for("user.user_bookings"))

    if booking.status != "Booked":
        flash("This booking cannot be cancelled.")
        return redirect(url_for("user.user_bookings"))

    if booking.trek.status != "Open":
        flash("Bookings can only be cancelled while the trek is open.")
        return redirect(url_for("user.user_bookings"))

    booking.status = "Cancelled"

    booking.trek.available_slots += 1

    db.session.commit()

    flash("Booking cancelled successfully.")

    return redirect(url_for("user.user_bookings"))