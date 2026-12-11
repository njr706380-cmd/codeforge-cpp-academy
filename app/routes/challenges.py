import hashlib

from flask import (Blueprint, abort, current_app, flash, g, jsonify, redirect,
                   render_template, request, url_for)
from sqlalchemy import select

from app.content.challenges import CHALLENGE_INDEX
from app.core.database import db_session
from app.models import CodingChallenge, CodingSubmission, Lesson, Stage
from app.routes.auth import login_required
from app.services.achievements import check_achievements
from app.services.execution import exec_state, runner_cfg, use_sandbox
from app.services.progress import build_overview
from app.services.runner import run_cpp

bp = Blueprint("challenges", __name__)


def normalize(text):
    """Ignores trailing spaces on each line and trailing blank lines."""
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def _context(cid):
    ch = db_session.get(CodingChallenge, cid)
    if ch is None:
        abort(404)
    lesson = db_session.get(Lesson, ch.lesson_id)
    stage = db_session.get(Stage, lesson.stage_id)
    spec = CHALLENGE_INDEX.get((stage.number, lesson.number, ch.title))
    if spec is None:
        abort(404)
    ov = build_overview(g.user.id)
    unlocked = any(e["lesson"].id == lesson.id and e["unlocked"]
                   for s in ov["stages"] for e in s["lessons"])
    return ch, lesson, stage, spec, unlocked


@bp.get("/challenge/<int:cid>")
@login_required
def page(cid):
    ch, lesson, stage, spec, unlocked = _context(cid)
    if not unlocked:
        flash("افتح الدرس أولاً للوصول إلى هذا التحدي.", "error")
        return redirect(url_for("main.path"))
    passed_before = db_session.scalar(select(CodingSubmission.id).where(
        CodingSubmission.user_id == g.user.id, CodingSubmission.challenge_id == ch.id,
        CodingSubmission.passed.is_(True)).limit(1)) is not None
    return render_template("challenge.html", ch=ch, spec=spec, example=spec["tests"][0],
                           stage_no=stage.number, lesson_no=lesson.number,
                           passed_before=passed_before)


@bp.post("/api/challenge/<int:cid>/submit")
def submit(cid):
    if g.user is None:
        return jsonify(status="unauthorized", message="انتهت الجلسة. سجّل الدخول من جديد."), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("code"), str):
        return jsonify(status="bad_request", message="طلب غير صالح."), 400
    code = data["code"]
    cfg = current_app.config
    if len(code.encode("utf-8")) > cfg["EXEC_MAX_CODE_BYTES"]:
        return jsonify(status="too_large", message="الكود أكبر من الحد المسموح."), 413

    ch, _lesson, _stage, spec, unlocked = _context(cid)
    if not unlocked:
        return jsonify(status="forbidden", message="هذا التحدي غير مفتوح لك بعد."), 403
    allowed, why = exec_state(g.user)
    if not allowed:
        off = cfg["EXEC_MODE"] == "off"
        return jsonify(status="disabled" if off else "forbidden", message=why), (503 if off else 403)

    results, passed_all = [], True
    for i, test in enumerate(spec["tests"], start=1):
        r = run_cpp(code, test["stdin"], runner_cfg(), sandbox=use_sandbox())
        if r["status"] == "busy":
            return jsonify(status="busy", message=r["message"]), 429
        ok = r["status"] == "success" and normalize(r["stdout"]) == normalize(test["expected"])
        item = {"n": i, "ok": ok, "status": r["status"]}
        if not ok:
            passed_all = False
            if r["status"] == "compile_error":
                item["detail"] = r["compile_output"]
            elif r["status"] != "success":
                item["detail"] = r["message"] or r["status"]
            elif i == 1:
                item["expected"], item["actual"] = test["expected"], r["stdout"]
            else:
                item["detail"] = "اختبار مخفي: ناتج برنامجك لم يطابق المتوقع. جرّب قيماً أخرى."
        results.append(item)
        if not ok:
            break

    # Only a hash of the code is stored, never the code itself.
    db_session.add(CodingSubmission(
        user_id=g.user.id, challenge_id=ch.id,
        code_sha256=hashlib.sha256(code.encode("utf-8")).hexdigest(), passed=passed_all))
    db_session.commit()
    new = check_achievements(g.user) if passed_all else []
    return jsonify(passed=passed_all, results=results, total=len(spec["tests"]),
                   achievements=new)
