from flask import Blueprint, current_app, g, jsonify, render_template, request

from app.content.samples import SAMPLES
from app.routes.auth import login_required
from app.services.execution import exec_state, runner_cfg, use_sandbox
from app.services.runner import run_cpp

bp = Blueprint("playground", __name__)


@bp.get("/playground")
@login_required
def page():
    return render_template("playground.html", samples=SAMPLES)


@bp.post("/api/run")
def run():
    if g.user is None:
        return jsonify(ok=False, status="unauthorized",
                       message="انتهت الجلسة. سجّل الدخول من جديد."), 401

    data = request.get_json(silent=True)
    if (not isinstance(data, dict) or not isinstance(data.get("code"), str)
            or not isinstance(data.get("stdin", ""), str)):
        return jsonify(ok=False, status="bad_request", message="طلب غير صالح."), 400

    code, stdin_text = data["code"], data.get("stdin", "")
    cfg = current_app.config
    if len(code.encode("utf-8")) > cfg["EXEC_MAX_CODE_BYTES"]:
        return jsonify(ok=False, status="too_large",
                       message=f"الكود أكبر من الحد المسموح ({cfg['EXEC_MAX_CODE_BYTES']} بايت)."), 413
    if len(stdin_text.encode("utf-8")) > cfg["EXEC_MAX_STDIN_BYTES"]:
        return jsonify(ok=False, status="too_large",
                       message="المدخلات أكبر من الحد المسموح."), 413

    allowed, why = exec_state(g.user)
    if not allowed:
        off = cfg["EXEC_MODE"] == "off"
        return jsonify(ok=False, status="disabled" if off else "forbidden",
                       message=why), (503 if off else 403)

    result = run_cpp(code, stdin_text, runner_cfg(), sandbox=use_sandbox())
    result["ok"] = result["status"] == "success"
    return jsonify(result), (429 if result["status"] == "busy" else 200)
