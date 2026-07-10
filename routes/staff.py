from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session
)

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/staff/dashboard")
def staff_dashboard():

    if session.get("role") != "staff":
        return redirect(url_for("authentication.login"))

    return render_template(
        "staff_dashboard.html",
        username=session.get("username")
    )