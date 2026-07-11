from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    flash,
    request
)

from models.models import db, User, Trek, Booking, TrekStaffAssignment

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/staff/dashboard")
def staff_dashboard():

    if session.get("role") != "staff":
        return redirect(url_for("authentication.login"))

    staff_id = session["user_id"]

    assignments = TrekStaffAssignment.query.filter_by(
        staff_id=staff_id
    ).all()

    assigned_treks = []

    for assignment in assignments:

        trek = Trek.query.get(assignment.trek_id)

        participant_count = Booking.query.filter_by(
            trek_id=trek.id,
            status="Booked"
        ).count()

        assigned_treks.append({
            "trek": trek,
            "participant_count": participant_count
        })

    return render_template(
        "staff_dashboard.html",
        username=session["username"],
        assigned_treks=assigned_treks
    )
@staff_bp.route("/staff/manage-trek/<int:trek_id>", methods=["GET", "POST"])
def manage_trek(trek_id):

    if session.get("role") != "staff":
        return redirect(url_for("authentication.login"))

    assignment = TrekStaffAssignment.query.filter_by(
        staff_id=session["user_id"],
        trek_id=trek_id
    ).first()

    if assignment is None:
        flash("You are not authorized to manage this trek.")
        return redirect(url_for("staff.staff_dashboard"))

    trek = Trek.query.get_or_404(trek_id)

    # Staff cannot manage pending treks
    if trek.status == "Pending":
        flash("This trek is awaiting admin approval.")
        return redirect(url_for("staff.staff_dashboard"))

    if request.method == "POST":

        if trek.status == "Approved":
            trek.available_slots = int(request.form["available_slots"])
        new_status = request.form["status"]

        allowed_transitions = {
            "Approved": ["Open"],
            "Open": ["Closed"],
            "Closed": ["Completed"],
            "Completed": []
        }

        if new_status not in allowed_transitions.get(trek.status, []):
            flash("Invalid status transition.")
            return redirect(
                url_for("staff.manage_trek", trek_id=trek.id)
            )

        trek.status = new_status
        if trek.status == "Completed":

            bookings = Booking.query.filter_by(
                trek_id=trek.id,
                status="Booked"
            ).all()

            for booking in bookings:
                booking.status = "Completed"
        db.session.commit()

        flash("Trek updated successfully.")

        return redirect(url_for("staff.staff_dashboard"))

    bookings = Booking.query.filter_by(
        trek_id=trek.id,
        status="Booked"
    ).all()

    return render_template(
        "staff_manage_trek.html",
        trek=trek,
        bookings=bookings
    )
@staff_bp.route("/staff/profile", methods=["GET", "POST"])
def staff_profile():

    if session.get("role") != "staff":
        return redirect(url_for("authentication.login"))

    staff = User.query.get_or_404(session["user_id"])

    if request.method == "POST":

        staff.phone_number = request.form["phone_number"]
        staff.bio = request.form["bio"]

        db.session.commit()

        flash("Profile updated successfully.")

        return redirect(url_for("staff.staff_profile"))

    return render_template(
        "staff_profile.html",
        staff=staff
    )