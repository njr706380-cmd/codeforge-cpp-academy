import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, g, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

from db import get_db, close_db, init_db


BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

SECRET_FILE = INSTANCE_DIR / "secret_key"

if not SECRET_FILE.exists():
    SECRET_FILE.write_text(secrets.token_hex(32), encoding="utf-8")

app = Flask(__name__, instance_path=str(INSTANCE_DIR))
app.config.update(
    SECRET_KEY=SECRET_FILE.read_text(encoding="utf-8").strip(),
    DATABASE=str(INSTANCE_DIR / "codeforge.db"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)

LESSONS = [
    {
        "id": 1,
        "title": "مقدمة إلى البرمجة",
        "english": "Introduction to Programming",
        "description": "تعرّف على مفهوم البرمجة والخوارزميات وكيفية التفكير المنطقي.",
        "level": "مبتدئ",
        "duration": "15 دقيقة",
        "topics": ["ما هي البرمجة؟", "ما هي الخوارزمية؟", "مراحل حل المشكلة"]
    },
    {
        "id": 2,
        "title": "مقدمة إلى لغة C++",
        "english": "Introduction to C++",
        "description": "اكتشف لغة C++ واستخداماتها ولماذا تُعد من أهم لغات البرمجة.",
        "level": "مبتدئ",
        "duration": "20 دقيقة",
        "topics": ["ما هي C++؟", "تاريخ اللغة", "المترجم Compiler"]
    },
    {
        "id": 3,
        "title": "تركيب برنامج C++",
        "english": "Structure of a C++ Program",
        "description": "افهم الأجزاء الأساسية التي يتكون منها أول برنامج C++.",
        "level": "مبتدئ",
        "duration": "25 دقيقة",
        "topics": ["#include", "using namespace std", "main function", "الأقواس"]
    },
    {
        "id": 4,
        "title": "الإخراج باستخدام cout",
        "english": "Output with cout",
        "description": "تعلّم كيف تعرض النصوص والنتائج على شاشة البرنامج.",
        "level": "مبتدئ",
        "duration": "20 دقيقة",
        "topics": ["iostream", "cout", "علامات الاقتباس", "endl"]
    },
    {
        "id": 5,
        "title": "الإدخال باستخدام cin",
        "english": "Input with cin",
        "description": "تعلّم استقبال البيانات من المستخدم وتخزينها.",
        "level": "مبتدئ",
        "duration": "20 دقيقة",
        "topics": ["cin", "معامل الإدخال", "المتغيرات"]
    },
    {
        "id": 6,
        "title": "المتغيرات وأنواع البيانات",
        "english": "Variables and Data Types",
        "description": "تعرّف على المتغيرات وأنواع البيانات الأساسية في C++.",
        "level": "مبتدئ",
        "duration": "30 دقيقة",
        "topics": ["int", "float", "double", "char", "bool", "string"]
    }
]


@app.teardown_appcontext
def teardown_db(error):
    close_db(error)


@app.before_request
def prepare_csrf():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)


@app.context_processor
def inject_user():
    user = None
    user_id = session.get("user_id")

    if user_id:
        user = get_db().execute(
            "SELECT id, username, email FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

    return {"current_user": user, "csrf_token": session.get("csrf_token")}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("سجّل الدخول أولاً لمتابعة هذه العملية.", "info")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def valid_csrf():
    sent = request.form.get("csrf_token", "")
    saved = session.get("csrf_token", "")
    return bool(saved and secrets.compare_digest(sent, saved))


@app.route("/")
def home():
    return render_template("index.html", lessons=LESSONS)


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if not valid_csrf():
            abort(400)

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if len(username) < 3 or len(username) > 30:
            flash("اسم المستخدم يجب أن يكون بين 3 و30 حرفاً.", "error")
            return render_template("register.html")

        if len(email) > 120 or "@" not in email or "." not in email:
            flash("أدخل بريداً إلكترونياً صحيحاً.", "error")
            return render_template("register.html")

        if len(password) < 8:
            flash("كلمة المرور يجب أن تتكون من 8 أحرف على الأقل.", "error")
            return render_template("register.html")

        db = get_db()

        try:
            cursor = db.execute(
                """INSERT INTO users (username, email, password_hash)
                   VALUES (?, ?, ?)""",
                (username, email, generate_password_hash(password))
            )
            db.commit()

            session.clear()
            session["user_id"] = cursor.lastrowid
            session["csrf_token"] = secrets.token_urlsafe(32)

            flash("تم إنشاء حسابك بنجاح. أهلاً بك في CODEFORGE!", "success")
            return redirect(url_for("dashboard"))

        except sqlite3.IntegrityError:
            flash("اسم المستخدم أو البريد الإلكتروني مستخدم مسبقاً.", "error")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if not valid_csrf():
            abort(400)

        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")

        user = get_db().execute(
            """SELECT * FROM users
               WHERE username = ? OR email = ?""",
            (identity, identity.lower())
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["csrf_token"] = secrets.token_urlsafe(32)

            flash("تم تسجيل الدخول بنجاح.", "success")
            return redirect(url_for("dashboard"))

        flash("بيانات الدخول غير صحيحة.", "error")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    if not valid_csrf():
        abort(400)

    session.clear()
    flash("تم تسجيل الخروج.", "info")
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    db = get_db()

    completed_rows = db.execute(
        "SELECT lesson_id FROM lesson_progress WHERE user_id = ?",
        (user_id,)
    ).fetchall()

    completed_ids = [row["lesson_id"] for row in completed_rows]
    total = len(LESSONS)
    completed = len([i for i in completed_ids if any(
        lesson["id"] == i for lesson in LESSONS
    )])

    percentage = round((completed / total) * 100) if total else 0

    return render_template(
        "dashboard.html",
        lessons=LESSONS,
        completed_ids=completed_ids,
        completed=completed,
        total=total,
        percentage=percentage
    )


@app.route("/lesson/<int:lesson_id>")
def lesson(lesson_id):
    selected = next(
        (item for item in LESSONS if item["id"] == lesson_id),
        None
    )

    if selected is None:
        abort(404)

    completed = False

    if session.get("user_id"):
        row = get_db().execute(
            """SELECT id FROM lesson_progress
               WHERE user_id = ? AND lesson_id = ?""",
            (session["user_id"], lesson_id)
        ).fetchone()
        completed = row is not None

    return render_template(
        "lesson.html",
        lesson=selected,
        completed=completed
    )


@app.route("/lesson/<int:lesson_id>/complete", methods=["POST"])
@login_required
def complete_lesson(lesson_id):
    if not valid_csrf():
        abort(400)

    if not any(item["id"] == lesson_id for item in LESSONS):
        abort(404)

    db = get_db()

    db.execute(
        """INSERT OR IGNORE INTO lesson_progress (user_id, lesson_id)
           VALUES (?, ?)""",
        (session["user_id"], lesson_id)
    )
    db.commit()

    flash("تم حفظ إنجاز الدرس في حسابك!", "success")
    return redirect(url_for("dashboard"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(400)
def bad_request(error):
    return "طلب غير صالح. أعد تحميل الصفحة وحاول مجدداً.", 400


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
