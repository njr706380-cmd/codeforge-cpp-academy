"""CODEFORGE configuration.

Values can be overridden with environment variables prefixed CODEFORGE_.
Secrets are never hard-coded: the secret key comes from the environment
or from instance/secret.key (created by scripts/gen_secret.py).
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"


def _env_bool(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def _load_secret_key():
    from_env = os.environ.get("CODEFORGE_SECRET_KEY")
    if from_env:
        return from_env
    key_file = INSTANCE_DIR / "secret.key"
    if key_file.exists():
        return key_file.read_text().strip()
    raise RuntimeError("No secret key. Run: python scripts/gen_secret.py")


def _exec_mode():
    mode = os.environ.get("CODEFORGE_EXEC_MODE", "").strip().lower()
    if mode in ("off", "admin", "everyone"):
        return mode
    return "admin" if _env_bool("CODEFORGE_EXEC_ENABLED", False) else "off"


class Config:
    # --- Server (127.0.0.1 = this phone only; change deliberately) ---
    HOST = os.environ.get("CODEFORGE_HOST", "127.0.0.1")
    PORT = _env_int("CODEFORGE_PORT", 5000)

    # --- Security / sessions ---
    SECRET_KEY = _load_secret_key()
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _env_bool("CODEFORGE_COOKIE_SECURE", False)
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 14  # 14 days
    MAX_CONTENT_LENGTH = 256 * 1024  # max request body: 256 KB

    # --- Database ---
    DATABASE_URL = os.environ.get(
        "CODEFORGE_DATABASE_URL", f"sqlite:///{INSTANCE_DIR / 'codeforge.db'}"
    )

    # --- Learning rules (defaults; will become editable platform settings) ---
    PASS_SCORE_PERCENT = _env_int("CODEFORGE_PASS_SCORE", 70)

    # --- C++ execution: DISABLED by default (no safe isolation on Termux) ---
    EXEC_MODE = _exec_mode()  # off | admin | everyone
    CODE_EXECUTION_ENABLED = EXEC_MODE != "off"
    EXEC_TIMEOUT_SECONDS = _env_int("CODEFORGE_EXEC_TIMEOUT", 5)
    EXEC_MAX_CODE_BYTES = 20_000
    EXEC_MAX_OUTPUT_BYTES = 64 * 1024
    EXEC_COMPILE_TIMEOUT_SECONDS = _env_int("CODEFORGE_COMPILE_TIMEOUT", 60)
    EXEC_MEMORY_MB = _env_int("CODEFORGE_EXEC_MEMORY_MB", 512)
    EXEC_MAX_STDIN_BYTES = 4096
    PROOT = os.environ.get("CODEFORGE_PROOT", "proot")
    ALLOW_REGISTRATION = _env_bool("CODEFORGE_ALLOW_REGISTRATION", True)
    PROOT_NO_SECCOMP = _env_bool("CODEFORGE_PROOT_NO_SECCOMP", True)
    CXX = os.environ.get("CODEFORGE_CXX", "clang++")
    TMP_DIR = BASE_DIR / "tmp"

    # Admin usernames (lowercase, comma separated). Admins can change platform
    # settings and, when execution is enabled, run C++ code.
    ADMINS = frozenset(
        u.strip().lower()
        for u in os.environ.get("CODEFORGE_ADMINS", "").split(",") if u.strip()
    )
