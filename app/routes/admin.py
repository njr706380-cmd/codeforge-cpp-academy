from functools import wraps

from flask import (Blueprint, abort, current_app, flash, g, redirect,
                   render_template, request, url_for)

from app.routes.auth import login_required
from app.core.security import is_admin
from app.services.execution import load_marker, sandbox_verified
from app.services.settings import (get_pass_percent, registration_open,
                                   set_pass_percent, set_registration_open)

bp = Blueprint("admin", __name__)


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not is_admin(g.user):
            abort(404)  # do not reveal that the page exists
        return view(*args, **kwargs)
    return login_required(wrapped)


@bp.route("/admin/settings", methods=["GET", "POST"])
@admin_required
def settings():
    if request.method == "POST":
        raw = request.form.get("pass_percent", "").strip()
        if not (raw.isdigit() and 1 <= int(raw) <= 100):
            flash("نسبة النجاح يجب أن تكون رقماً من 1 إلى 100.", "error")
            return redirect(url_for("admin.settings"))
        set_pass_percent(int(raw))
        if request.form.get("reg_form") == "1":
            set_registration_open(request.form.get("allow_registration") == "1")
        flash("تم حفظ الإعدادات.", "success")
        return redirect(url_for("admin.settings"))
    return render_template("admin_settings.html", pass_percent=get_pass_percent(),
                           reg_open=registration_open(),
                           exec_mode=current_app.config["EXEC_MODE"],
                           sandbox_ok=sandbox_verified(), marker=load_marker())
