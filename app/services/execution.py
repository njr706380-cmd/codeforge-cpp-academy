"""Who may run code right now (EXEC_MODE: off | admin | everyone)."""
import json
import shutil

from flask import current_app

from app.core.security import is_admin
from app.services.runner import RUNNER_VERSION
from config import INSTANCE_DIR

MARKER = INSTANCE_DIR / "sandbox_verified.json"


def load_marker():
    try:
        data = json.loads(MARKER.read_text())
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def sandbox_verified():
    """True only if scripts/sandbox_check.py passed for this runner version."""
    data = load_marker()
    return bool(data and data.get("runner_version") == RUNNER_VERSION
                and shutil.which(current_app.config.get("PROOT", "proot")) is not None)


def use_sandbox():
    return current_app.config["EXEC_MODE"] == "everyone"


def runner_cfg():
    """Flask config plus the proot variant that the check found to work."""
    cfg = dict(current_app.config)
    data = load_marker() or {}
    cfg["PROOT_NO_SECCOMP"] = bool(data.get("no_seccomp", True))
    cfg["PROOT_WIDE_BINDS"] = bool(data.get("wide_binds", False))
    return cfg


def exec_state(user):
    """Returns (allowed, reason_in_arabic_when_not_allowed)."""
    mode = current_app.config["EXEC_MODE"]
    if mode == "off":
        return False, "تشغيل الأكواد معطّل حالياً على هذا الخادم."
    if user is None:
        return False, "سجّل الدخول لتشغيل الأكواد."
    if mode == "admin":
        if is_admin(user):
            return True, ""
        return False, "تشغيل الأكواد متاح حالياً لمشرف المنصة فقط."
    if not sandbox_verified():
        return False, ("تشغيل الأكواد للجميع متوقف حتى يجتاز الخادم فحص العزل. "
                       "على الهاتف شغّل الخادم بالأمر: bash start.sh")
    return True, ""
