"""Platform settings stored in the database (fall back to config defaults)."""
from flask import current_app

from app.core.database import db_session
from app.models import Setting

PASS_KEY = "pass_percent"
REG_KEY = "allow_registration"


def get_pass_percent():
    row = db_session.get(Setting, PASS_KEY)
    if row is not None:
        try:
            value = int(row.value)
            if 1 <= value <= 100:
                return value
        except ValueError:
            pass
    return current_app.config["PASS_SCORE_PERCENT"]


def _set(key, value):
    row = db_session.get(Setting, key)
    if row is None:
        db_session.add(Setting(key=key, value=str(value)))
    else:
        row.value = str(value)
    db_session.commit()


def set_pass_percent(value):
    _set(PASS_KEY, value)


def registration_open():
    row = db_session.get(Setting, REG_KEY)
    if row is not None:
        return row.value == "1"
    return bool(current_app.config.get("ALLOW_REGISTRATION", True))


def set_registration_open(flag):
    _set(REG_KEY, "1" if flag else "0")
