#!/data/data/com.termux/files/usr/bin/bash
# Usage:  bash start.sh        (this phone only)
#         bash start.sh lan    (students on the same Wi-Fi / hotspot)
# Override the execution mode:  FORCE_MODE=admin bash start.sh
cd "$(dirname "$0")" || exit 1
. .venv/bin/activate

pip install -q waitress >/dev/null 2>&1 || true

HOST=127.0.0.1
[ "$1" = "lan" ] && HOST=0.0.0.0
PORT=${CODEFORGE_PORT:-5000}

unset CODEFORGE_EXEC_MODE   # a stale value from this terminal must not win
if [ -n "$FORCE_MODE" ]; then
  export CODEFORGE_EXEC_MODE="$FORCE_MODE"
elif python scripts/sandbox_check.py --ensure; then
  export CODEFORGE_EXEC_MODE=everyone
elif [ -n "$CODEFORGE_ADMINS" ]; then
  export CODEFORGE_EXEC_MODE=admin
else
  export CODEFORGE_EXEC_MODE=off
  echo ">> التشغيل مقفل للجميع. لتجربته بحسابك: export CODEFORGE_ADMINS=اسم_المستخدم ثم أعد bash start.sh"
fi
echo ">> وضع تشغيل الأكواد: $CODEFORGE_EXEC_MODE"

if [ "$HOST" = "0.0.0.0" ]; then
  IP=$(python - <<'PY'
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    s.connect(("8.8.8.8", 80))
    print(s.getsockname()[0])
except OSError:
    print("IP-غير-معروف")
PY
)
  echo ">> رابط الطلاب: http://$IP:$PORT"
fi

termux-wake-lock 2>/dev/null
if command -v waitress-serve >/dev/null 2>&1; then
  exec waitress-serve --listen="$HOST:$PORT" --threads=6 run:app
else
  export CODEFORGE_HOST="$HOST" CODEFORGE_PORT="$PORT"
  exec python run.py
fi
