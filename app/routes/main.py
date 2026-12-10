from flask import Blueprint, g, render_template

from app.content.curriculum import STAGES
from app.services.progress import build_overview

bp = Blueprint("main", __name__)


def _overview():
    return build_overview(g.user.id if g.user else None)


@bp.get("/")
def home():
    return render_template("home.html", stages=STAGES, ov=_overview())


@bp.get("/path")
def path():
    return render_template("path.html", ov=_overview())


@bp.get("/healthz")
def healthz():
    return "ok", 200, {"Content-Type": "text/plain"}
