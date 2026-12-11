import re
import unicodedata
from functools import wraps

from flask import (Blueprint, current_app, flash, g, redirect, render_template,
                   request, session, url_for)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.core.database import db_session, utcnow
from app.models import User
from app.core.security import LoginLimiter, safe_next, verify_csrf
from app.services.settings import registration_open

bp = Blueprint("auth", __name__)

USERNAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,29}$")
_dummy_hash = None


def _get_dummy_hash():
    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = generate_password_hash("not-a-real-password")
    return _dummy_hash


def init_auth(app):
    app.extensions["login_limiter"] = LoginLimiter()

    @app.before_request
    def _load_user():
        verify_csrf()
        uid = session.get("user_id")
        g.user = db_session.get(User, uid) if uid else None
        if uid and g.user is None:
            session.pop("user_id", None)

    @app.after_request
    def _no_store(resp):
        if getattr(g, "user", None) is not None:
            resp.headers["Cache-Control"] = "no-store"
        return resp


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            nxt = request.full_path.rstrip("?")
            return redirect(url_for("auth.login", next=nxt))
        return view(*args, **kwargs)
    return wrapped


def _start_session(user):
    session.clear()  # prevents session fixation
    session["user_id"] = user.id
    session.permanent = True


def _clean_name(raw):
    name = " ".join(raw.split())
    if any(unicodedata.category(ch).startswith("C") for ch in name):
        return ""
    return name


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("auth.profile"))
    if not registration_open():
        return render_template("register_closed.html"), 403
    if request.method == "GET":
        return render_template("register.html", form={})

    username = request.form.get("username", "").strip().lower()
    display = _clean_name(request.form.get("display_name", ""))
    password = request.form.get("password", "")
    confirm = request.form.get("confirm", "")

    errors = []
    if not 2 <= len(display) <= 60:
        errors.append("الاسم يجب أن يكون من 2 إلى 60 حرفاً بدون رموز تحكم.")
    if not USERNAME_RE.match(username):
        errors.append("اسم المستخدم: 3 إلى 30 حرفاً إنجليزياً أو أرقاماً أو _ ويبدأ بحرف.")
    if not 8 <= len(password) <= 128:
        errors.append("كلمة المرور يجب أن تكون من 8 إلى 128 حرفاً.")
    elif password.lower() == username:
        errors.append("كلمة المرور لا يجوز أن تطابق اسم المستخدم.")
    if password != confirm:
        errors.append("تأكيد كلمة المرور غير مطابق.")
    if not errors and db_session.scalar(select(User).where(User.username == username)):
        errors.append("اسم المستخدم مستخدم مسبقاً.")

    form = {"username": username, "display_name": display}
    if errors:
        return render_template("register.html", errors=errors, form=form), 400

    user = User(username=username, display_name=display,
                password_hash=generate_password_hash(password, method="scrypt"))
    db_session.add(user)
    try:
        db_session.commit()
    except IntegrityError:
        db_session.rollback()
        return render_template("register.html",
                               errors=["اسم المستخدم مستخدم مسبقاً."], form=form), 400

    _start_session(user)
    flash("تم إنشاء حسابك بنجاح. أهلاً بك!", "success")
    return redirect(url_for("auth.profile"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("auth.profile"))
    nxt = request.values.get("next", "")
    if request.method == "GET":
        return render_template("login.html", form={}, next=nxt)

    username = request.form.get("username", "").strip().lower()[:30]
    password = request.form.get("password", "")[:128]
    limiter = current_app.extensions["login_limiter"]
    key = f"{request.remote_addr}|{username}"

    if limiter.blocked(key):
        return render_template("login.html", form={"username": username}, next=nxt,
                               errors=["محاولات كثيرة. حاول بعد 10 دقائق."]), 429

    user = db_session.scalar(select(User).where(User.username == username))
    ok = check_password_hash(user.password_hash if user else _get_dummy_hash(), password)
    if not (user and ok):
        limiter.fail(key)
        return render_template("login.html", form={"username": username}, next=nxt,
                               errors=["اسم المستخدم أو كلمة المرور غير صحيحة."]), 401

    limiter.reset(key)
    user.last_login_at = utcnow()
    db_session.commit()
    _start_session(user)
    return redirect(safe_next(nxt) or url_for("auth.profile"))


@bp.post("/logout")
def logout():
    session.clear()
    flash("تم تسجيل الخروج.", "info")
    return redirect(url_for("main.home"))


@bp.get("/profile")
@login_required
def profile():
    from app.services.progress import build_overview
    return render_template("profile.html", ov=build_overview(g.user.id))
