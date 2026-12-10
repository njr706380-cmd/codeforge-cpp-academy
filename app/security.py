"""CSRF protection, login rate limiting, safe redirects."""
import hmac
import secrets
import threading
import time

from flask import abort, request, session


def csrf_token():
    token = session.get("_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf"] = token
    return token


def verify_csrf():
    if request.method not in ("POST", "PUT", "PATCH", "DELETE"):
        return
    sent = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    expected = session.get("_csrf", "")
    if not expected or not hmac.compare_digest(sent.encode(), expected.encode()):
        abort(400)


def safe_next(target):
    """Allow only same-site absolute paths like /profile."""
    if target and target.startswith("/") and not target.startswith(("//", "/\\")):
        return target
    return None


class LoginLimiter:
    """In-memory limiter (single process). Resets when the server restarts."""

    def __init__(self, max_attempts=5, window_seconds=600):
        self.max_attempts = max_attempts
        self.window = window_seconds
        self._fails = {}
        self._lock = threading.Lock()

    def _recent(self, key, now):
        items = [t for t in self._fails.get(key, []) if now - t < self.window]
        if items:
            self._fails[key] = items
        else:
            self._fails.pop(key, None)
        return items

    def blocked(self, key):
        with self._lock:
            return len(self._recent(key, time.monotonic())) >= self.max_attempts

    def fail(self, key):
        with self._lock:
            now = time.monotonic()
            self._recent(key, now)
            self._fails.setdefault(key, []).append(now)
            if len(self._fails) > 5000:  # memory guard
                for k in list(self._fails):
                    self._recent(k, now)

    def reset(self, key):
        with self._lock:
            self._fails.pop(key, None)


def is_admin(user):
    """True when the user's username is listed in CODEFORGE_ADMINS."""
    from flask import current_app
    return bool(user) and user.username in current_app.config.get("ADMINS", ())
