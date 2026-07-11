from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from models.models import db, User, Trek, Booking, TrekStaffAssignment
admin_bp = Blueprint("admin", __name__)
from sqlalchemy import or_

@admin_bp.route("/admin/dashboard")
def admin_dashboard():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    total_treks = Trek.query.count()

    total_users = User.query.filter_by(role="user").count()

    total_staff = User.query.filter_by(role="staff").count()

    pending_staff = User.query.filter_by(
        role="staff",
        approval_status="Pending"
    ).count()

    total_bookings = Booking.query.count()

    return render_template(
        "admin_dashboard.html",
        username=session.get("username"),
        total_treks=total_treks,
        total_users=total_users,
        total_staff=total_staff,
        pending_staff=pending_staff,
        total_bookings=total_bookings
    )


@admin_bp.route("/admin/staff")
def manage_staff():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    staff_members = User.query.filter_by(role="staff").all()

    return render_template(
        "manage_staff.html",
        staff_members=staff_members,
        username=session.get("username")
    )


@admin_bp.route("/admin/approve_staff/<int:staff_id>")
def approve_staff(staff_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    staff = User.query.get_or_404(staff_id)

    staff.approval_status = "Approved"

    db.session.commit()

    flash("Staff approved successfully.")

    return redirect(url_for("admin.manage_staff"))


@admin_bp.route("/admin/reject_staff/<int:staff_id>")
def reject_staff(staff_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    staff = User.query.get_or_404(staff_id)

    staff.approval_status = "Rejected"

    db.session.commit()

    flash("Staff rejected.")

    return redirect(url_for("admin.manage_staff"))


@admin_bp.route("/admin/blacklist_staff/<int:staff_id>")
def blacklist_staff(staff_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    staff = User.query.get_or_404(staff_id)

    staff.is_blacklisted = True

    db.session.commit()

    flash("Staff blacklisted.")

    return redirect(url_for("admin.manage_staff"))

@admin_bp.route("/admin/unblacklist_staff/<int:staff_id>")
def unblacklist_staff(staff_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    staff = User.query.get_or_404(staff_id)

    staff.is_blacklisted = False

    db.session.commit()

    flash("Staff unblacklisted.")

    return redirect(url_for("admin.manage_staff"))
@admin_bp.route("/admin/treks")
def manage_treks():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    treks = Trek.query.all()

    return render_template(
        "manage_treks.html",
        treks=treks,
        username=session.get("username")
    )
@admin_bp.route("/admin/create_trek", methods=["GET", "POST"])
def create_trek():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    approved_staff = User.query.filter_by(
        role="staff",
        approval_status="Approved",
        is_blacklisted=False
    ).all()

    if request.method == "POST":

        name = request.form["name"]
        location = request.form["location"]
        difficulty = request.form["difficulty"]
        duration = int(request.form["duration"])
        available_slots = int(request.form["available_slots"])

        start_date = datetime.strptime(
            request.form["start_date"],
            "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            request.form["end_date"],
            "%Y-%m-%d"
        ).date()

        status = request.form["status"]
        description = request.form["description"]

        trek = Trek(
            name=request.form["name"],
            location=request.form["location"],
            difficulty=request.form["difficulty"],
            duration=request.form["duration"],
            available_slots=request.form["available_slots"],
            start_date=datetime.strptime(request.form["start_date"], "%Y-%m-%d").date(),
            end_date=datetime.strptime(request.form["end_date"], "%Y-%m-%d").date(),
            status=request.form["status"],     
            description=request.form["description"]
        )

        db.session.add(trek)
        db.session.commit()

        staff_id = request.form["staff_id"]

        if staff_id != "":

            assignment = TrekStaffAssignment(
                trek_id=trek.id,
                staff_id=int(staff_id)
            )

            db.session.add(assignment)
            db.session.commit()

        flash("Trek created successfully.")

        return redirect(url_for("admin.manage_treks"))

    return render_template(
        "create_trek.html",
        staff_members=approved_staff
    )
@admin_bp.route("/admin/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    trek = Trek.query.get_or_404(trek_id)

    approved_staff = User.query.filter_by(
        role="staff",
        approval_status="Approved",
        is_blacklisted=False
    ).all()

    assignment = TrekStaffAssignment.query.filter_by(
        trek_id=trek.id
    ).first()

    if request.method == "POST":

        # Completed treks cannot be edited
        if trek.status == "Completed":
            flash("Completed treks cannot be modified.")
            return redirect(url_for("admin.manage_treks"))

        # Only Pending and Approved treks can have all details edited
        if trek.status in ["Pending", "Approved"]:

            trek.name = request.form["name"]
            trek.location = request.form["location"]
            trek.difficulty = request.form["difficulty"]
            trek.duration = int(request.form["duration"])
            trek.available_slots = int(request.form["available_slots"])

            trek.start_date = datetime.strptime(
                request.form["start_date"],
                "%Y-%m-%d"
            ).date()

            trek.end_date = datetime.strptime(
                request.form["end_date"],
                "%Y-%m-%d"
            ).date()

            trek.description = request.form["description"]

            staff_id = request.form["staff_id"]

            if assignment:

                if staff_id == "":
                    db.session.delete(assignment)
                else:
                    assignment.staff_id = int(staff_id)

            else:

                if staff_id != "":
                    new_assignment = TrekStaffAssignment(
                        trek_id=trek.id,
                        staff_id=int(staff_id)
                    )
                    db.session.add(new_assignment)

        # Status transition (applies to Pending, Approved, Open and Closed)
        new_status = request.form["status"]

        allowed_transitions = {
            "Pending": ["Pending", "Approved"],
            "Approved": ["Approved", "Open"],
            "Open": ["Open", "Closed"],
            "Closed": ["Closed", "Completed"],
            "Completed": []
        }

        if new_status not in allowed_transitions[trek.status]:
            flash("Invalid status transition.")
            return redirect(url_for("admin.edit_trek", trek_id=trek.id))

        trek.status = new_status
        if new_status == "Completed":

            bookings = Booking.query.filter_by(
                trek_id=trek.id,
                status="Booked"
            ).all()

            for booking in bookings:
                booking.status = "Completed"
        db.session.commit()

        flash("Trek updated successfully.")

        return redirect(url_for("admin.manage_treks"))

    # This MUST be outside the POST block
    return render_template(
        "edit_trek.html",
        trek=trek,
        staff_members=approved_staff,
        assignment=assignment
    )
@admin_bp.route("/admin/delete_trek/<int:trek_id>")
def delete_trek(trek_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    trek = Trek.query.get_or_404(trek_id)

    # Don't allow deleting completed treks
    if trek.status == "Completed":
        flash("Completed treks cannot be deleted.")
        return redirect(url_for("admin.manage_treks"))

    # Don't allow deleting treks that already have bookings
    if Booking.query.filter_by(trek_id=trek.id).first():
        flash("Cannot delete a trek with existing bookings.")
        return redirect(url_for("admin.manage_treks"))

    TrekStaffAssignment.query.filter_by(trek_id=trek.id).delete()

    db.session.delete(trek)
    db.session.commit()

    flash("Trek deleted successfully.")

    return redirect(url_for("admin.manage_treks"))
@admin_bp.route("/admin/users")
def manage_users():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    users = User.query.filter_by(role="user").all()

    return render_template(
        "manage_users.html",
        users=users,
        username=session.get("username")
    )


@admin_bp.route("/admin/blacklist_user/<int:user_id>")
def blacklist_user(user_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = True

    db.session.commit()

    flash("User blacklisted successfully.")

    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/admin/unblacklist_user/<int:user_id>")
def unblacklist_user(user_id):

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    user = User.query.get_or_404(user_id)

    user.is_blacklisted = False

    db.session.commit()

    flash("User unblacklisted successfully.")

    return redirect(url_for("admin.manage_users"))

@admin_bp.route("/admin/bookings")
def view_bookings():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    bookings = Booking.query.all()

    return render_template(
        "view_bookings.html",
        bookings=bookings,
        username=session.get("username")
    )
@admin_bp.route("/admin/search")
def search():

    if session.get("role") != "admin":
        return redirect(url_for("authentication.login"))

    query = request.args.get("query", "").strip()

    treks = Trek.query.filter(
        or_(
            Trek.name.ilike(f"%{query}%"),
            Trek.location.ilike(f"%{query}%")
        )
    ).all()

    users = User.query.filter(
        User.role == "user",
        or_(
            User.username.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%")
        )
    ).all()

    staff = User.query.filter(
        User.role == "staff",
        or_(
            User.username.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%")
        )
    ).all()

    if query.isdigit():

        trek_by_id = Trek.query.filter_by(id=int(query)).first()

        if trek_by_id and trek_by_id not in treks:
            treks.append(trek_by_id)

        user_by_id = User.query.filter(
            User.id == int(query),
            User.role == "user"
        ).first()

        if user_by_id and user_by_id not in users:
            users.append(user_by_id)

        staff_by_id = User.query.filter(
            User.id == int(query),
            User.role == "staff"
        ).first()

        if staff_by_id and staff_by_id not in staff:
            staff.append(staff_by_id)

    return render_template(
        "search.html",
        query=query,
        treks=treks,
        users=users,
        staff=staff
    )
