import json

from flask import (Blueprint, abort, flash, g, redirect, render_template,
                   request, url_for)
from sqlalchemy import select

from app.core.database import db_session, utcnow
from app.models import CodingChallenge, QuizAttempt, QuizQuestion
from app.routes.auth import login_required
from app.services.achievements import check_achievements
from app.services.progress import build_overview, complete_lesson
from app.services.settings import get_pass_percent

bp = Blueprint("learn", __name__)


def _find(ov, stage_no, lesson_no=None):
    s = next((x for x in ov["stages"] if x["stage"].number == stage_no), None)
    if lesson_no is None or s is None:
        return s, None, None
    for i, item in enumerate(s["lessons"]):
        if item["lesson"].number == lesson_no:
            return s, i, item
    return s, None, None


def _announce(titles):
    for t in titles:
        flash(f"🏆 إنجاز جديد: {t}", "success")


@bp.get("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", ov=build_overview(g.user.id))


@bp.get("/stage/<int:number>")
@login_required
def stage(number):
    s, _, _ = _find(build_overview(g.user.id), number)
    if s is None:
        abort(404)
    if s["status"] == "soon":
        flash("محتوى هذه المرحلة قيد الإعداد.", "info")
        return redirect(url_for("main.path"))
    if s["status"] == "locked":
        flash("أكمل المرحلة السابقة (دروسها واختبارها) لفتح هذه المرحلة.", "error")
        return redirect(url_for("main.path"))
    return render_template("stage.html", s=s)


@bp.get("/learn/<int:stage_no>/<int:lesson_no>")
@login_required
def lesson(stage_no, lesson_no):
    s, i, item = _find(build_overview(g.user.id), stage_no, lesson_no)
    if item is None:
        abort(404)
    if not item["unlocked"]:
        flash("أكمل الدرس السابق أولاً لفتح هذا الدرس.", "error")
        if s["status"] in ("locked", "soon"):
            return redirect(url_for("main.path"))
        return redirect(url_for("learn.stage", number=stage_no))
    body = json.loads(item["lesson"].body or "{}")
    prev_item = s["lessons"][i - 1] if i > 0 else None
    next_item = s["lessons"][i + 1] if i + 1 < len(s["lessons"]) else None
    challenges = db_session.scalars(
        select(CodingChallenge).where(CodingChallenge.lesson_id == item["lesson"].id)
        .order_by(CodingChallenge.id)).all()
    return render_template("lesson.html", s=s, item=item, body=body, challenges=challenges,
                           prev_item=prev_item, next_item=next_item)


@bp.post("/learn/<int:stage_no>/<int:lesson_no>/complete")
@login_required
def complete(stage_no, lesson_no):
    _, _, item = _find(build_overview(g.user.id), stage_no, lesson_no)
    if item is None:
        abort(404)
    result = complete_lesson(g.user, item["lesson"].id)
    if result == "locked":
        flash("لا يمكن إكمال هذا الدرس قبل إكمال الدرس السابق.", "error")
        return redirect(url_for("learn.stage", number=stage_no))
    if result == "ok":
        flash("أحسنت! أكملت الدرس.", "success")
        _announce(check_achievements(g.user))

    s, i, _ = _find(build_overview(g.user.id), stage_no, lesson_no)
    if s is not None and i is not None:
        if i + 1 < len(s["lessons"]) and s["lessons"][i + 1]["unlocked"]:
            nxt = s["lessons"][i + 1]["lesson"]
            return redirect(url_for("learn.lesson", stage_no=stage_no, lesson_no=nxt.number))
        if s["quiz"] and s["quiz"]["unlocked"] and not s["quiz"]["passed"]:
            flash("أنهيت دروس المرحلة. اجتز الاختبار لفتح المرحلة التالية.", "info")
            return redirect(url_for("learn.quiz", stage_no=stage_no))
    return redirect(url_for("learn.stage", number=stage_no))


# ---------------------------------------------------------------- quizzes

def _gate_quiz(stage_no):
    """Returns (redirect_or_None, stage, quiz_info)."""
    ov = build_overview(g.user.id)
    s, _, _ = _find(ov, stage_no)
    if s is None:
        abort(404)
    qi = s.get("quiz")
    if qi is None:
        flash("لا يوجد اختبار لهذه المرحلة بعد.", "info")
        return redirect(url_for("main.path")), s, None
    if not qi["unlocked"]:
        flash("أكمل جميع دروس المرحلة أولاً لفتح الاختبار.", "error")
        if s["status"] in ("locked", "soon"):
            return redirect(url_for("main.path")), s, None
        return redirect(url_for("learn.stage", number=stage_no)), s, None
    return None, s, qi


def _questions(quiz_id):
    return db_session.scalars(
        select(QuizQuestion).where(QuizQuestion.quiz_id == quiz_id)
        .order_by(QuizQuestion.position)).all()


def _to_index(raw, n):
    try:
        i = int(raw)
    except (TypeError, ValueError):
        return None
    return i if 0 <= i < n else None


@bp.get("/quiz/<int:stage_no>")
@login_required
def quiz(stage_no):
    resp, s, qi = _gate_quiz(stage_no)
    if resp is not None:
        return resp
    view = [{"id": q.id, "kind": q.kind, "prompt": q.prompt, "code": q.code,
             "options": json.loads(q.options_json)} for q in _questions(qi["quiz"].id)]
    threshold = qi["quiz"].pass_percent or get_pass_percent()
    return render_template("quiz.html", s=s, qi=qi, questions=view, threshold=threshold)


@bp.post("/quiz/<int:stage_no>/submit")
@login_required
def quiz_submit(stage_no):
    resp, s, qi = _gate_quiz(stage_no)
    if resp is not None:
        return resp
    questions = _questions(qi["quiz"].id)
    answers, results, correct = {}, [], 0
    for q in questions:
        options = json.loads(q.options_json)
        chosen = _to_index(request.form.get(f"q{q.id}"), len(options))
        right = json.loads(q.correct_json)
        ok = chosen == right
        correct += 1 if ok else 0
        answers[str(q.id)] = chosen
        results.append({"prompt": q.prompt, "code": q.code, "options": options,
                        "chosen": chosen, "correct": right, "ok": ok,
                        "explanation": q.explanation})

    total = len(questions)
    percent = (correct * 100 // total) if total else 0
    threshold = qi["quiz"].pass_percent or get_pass_percent()
    passed = percent >= threshold

    db_session.add(QuizAttempt(user_id=g.user.id, quiz_id=qi["quiz"].id,
                               score_percent=percent, passed=passed,
                               answers_json=json.dumps(answers)))
    g.user.last_learning_at = utcnow()
    db_session.commit()

    if passed:
        _announce(check_achievements(g.user, quiz_percent=percent))
    ov = build_overview(g.user.id)
    next_stage = next((x for x in ov["stages"]
                       if x["stage"].number == stage_no + 1
                       and x["status"] in ("open", "completed")), None)
    return render_template("quiz_result.html", s=s, results=results, correct=correct,
                           total=total, percent=percent, passed=passed,
                           threshold=threshold, next_stage=next_stage)
