# CODEFORGE - C++ Academy

Learn the Logic. Write the Code. Build Your Future.

Interactive Arabic platform for learning C++ (Flask + SQLite), built for Termux.

## Setup
    python -m venv --system-site-packages .venv
    . .venv/bin/activate
    python scripts/gen_secret.py

## Security note
Running student code is DISABLED by default (CODE_EXECUTION_ENABLED=False).
Termux has no real isolation (no root, no unshare, no Landlock).
