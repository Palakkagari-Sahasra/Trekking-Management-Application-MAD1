from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session
)

user_bp = Blueprint("user", __name__)


@user_bp.route("/user/dashboard")
def user_dashboard():

    if session.get("role") != "user":
        return redirect(url_for("authentication.login"))

    return render_template(
        "user_dashboard.html",
        username=session.get("username")
    )