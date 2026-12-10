"""Checks sandbox mode and records the proot settings that work on this phone.

  python scripts/sandbox_check.py            full check (always runs)
  python scripts/sandbox_check.py --ensure   exit 0 at once if already verified,
                                             otherwise run the full check
Writes instance/sandbox_verified.json on success and docs/sandbox_report.txt always.
"""
import json
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import INSTANCE_DIR, Config  # noqa: E402
from app.services import runner  # noqa: E402

MARKER = INSTANCE_DIR / "sandbox_verified.json"
REPORT = ROOT / "docs" / "sandbox_report.txt"
cfg = {k: getattr(Config, k) for k in dir(Config) if k.isupper()}
cfg["EXEC_TIMEOUT_SECONDS"] = 4

# (PROOT_NO_SECCOMP, wide binds)
VARIANTS = [(True, False), (False, False), (True, True), (False, True)]

PROBE_CODE = '''#include<iostream>
#include<fstream>
#include<string>
using namespace std;
int main()
{
    ifstream f("@PROBE@");
    string s;
    if (f && getline(f, s)) cout << "READ_OK:" << s << endl;
    else cout << "BLOCKED" << endl;
    ofstream w("@WRITE@");
    if (w) cout << "WRITE_OK" << endl;
    else cout << "WRITE_BLOCKED" << endl;
    return 0;
}
'''
HELLO = ('#include<iostream>\nusing namespace std;\nint main()\n{\n'
         '    cout << "Hello" << endl;\n    return 0;\n}\n')
SUM = ('#include<iostream>\nusing namespace std;\nint main()\n{\n    int a, b;\n'
       '    cin >> a >> b;\n    cout << a + b << endl;\n    return 0;\n}\n')
LOOP = "int main()\n{\n    while (true) {}\n}\n"
FLOOD = ('#include<iostream>\nusing namespace std;\nint main()\n{\n'
         '    while (true) cout << "x";\n}\n')
MEMORY = ('#include<vector>\n#include<iostream>\nusing namespace std;\nint main()\n{\n'
          '    vector<char> v(1000000000, 1);\n    cout << (int)v[500000000] << endl;\n    return 0;\n}\n')

LOG = []


def say(msg=""):
    print(msg)
    LOG.append(str(msg))


def marker_ok():
    try:
        data = json.loads(MARKER.read_text())
    except (OSError, ValueError):
        return False
    return (isinstance(data, dict) and data.get("runner_version") == runner.RUNNER_VERSION
            and shutil.which(cfg["PROOT"]) is not None)


def detail(r):
    say(f"      status={r['status']} message={r['message'][:150]}")
    for key in ("compile_output", "stderr", "stdout"):
        if r[key]:
            say(f"      {key}={r[key][:400]!r}")


def step(name, ok, r=None, mandatory=True):
    say(f"{'PASS' if ok else ('FAIL' if mandatory else 'WARN')}  {name}")
    if not ok and r:
        detail(r)
    return ok or not mandatory


def run_variant(probe_code, target):
    """Returns 'ok', 'broken' (proot does not work with these settings) or 'unsafe'."""
    r = runner.run_cpp(HELLO, "", cfg, sandbox=True)
    if not step("sandbox: hello world runs", r["status"] == "success" and r["stdout"] == "Hello\n", r):
        return "broken"
    inside = runner.run_cpp(probe_code, "", cfg, sandbox=True)
    safe = inside["stdout"] == "BLOCKED\nWRITE_BLOCKED\n" and not target.exists()
    if not step("sandbox: project files are hidden and not writable", safe, inside):
        return "unsafe"
    good = True
    r = runner.run_cpp(SUM, "4 6", cfg, sandbox=True)
    good &= step("sandbox: stdin works", r["status"] == "success" and r["stdout"].strip() == "10", r)
    r = runner.run_cpp(LOOP, "", cfg, sandbox=True)
    good &= step("sandbox: infinite loop is stopped", r["status"] == "timeout", r)
    r = runner.run_cpp(FLOOD, "", cfg, sandbox=True)
    good &= step("sandbox: output flood is stopped", r["status"] in ("output_limit", "timeout"), r)
    r = runner.run_cpp(MEMORY, "", cfg, sandbox=True)
    step("sandbox: 1 GB allocation is refused (advisory only)",
         r["status"] in ("runtime_error", "timeout"), r, mandatory=False)
    return "ok" if good else "broken"


def finish(success):
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(LOG) + "\n", encoding="utf-8")
    say(f"\n(التقرير الكامل: {REPORT})")
    return 0 if success else 1


def main():
    if "--ensure" in sys.argv and marker_ok():
        print("العزل موثَّق مسبقاً.")
        return 0
    MARKER.unlink(missing_ok=True)

    if not shutil.which(cfg["PROOT"]):
        say("proot غير مثبت. جارٍ تثبيته (pkg install -y proot) ...")
        subprocess.run(["pkg", "install", "-y", "proot"])
        if not shutil.which(cfg["PROOT"]):
            say("تعذّر تثبيت proot. نفّذ يدوياً: pkg install proot")
            return finish(False)

    probe = INSTANCE_DIR / ".sandbox_probe"
    target = INSTANCE_DIR / "sandbox_write_test.txt"
    token = secrets.token_hex(16)
    probe.write_text(token + "\n")
    target.unlink(missing_ok=True)
    code = PROBE_CODE.replace("@PROBE@", str(probe)).replace("@WRITE@", str(target))
    try:
        control = runner.run_cpp(code, "", cfg, sandbox=False)
        valid = control["stdout"] == f"READ_OK:{token}\nWRITE_OK\n"
        step("control: an unconfined run CAN read the probe (the test is valid)", valid, control)
        target.unlink(missing_ok=True)
        if not valid:
            say("المترجم العادي لا يعمل، لذلك لا يمكن إجراء فحص العزل.")
            return finish(False)

        for no_seccomp, wide in VARIANTS:
            cfg["PROOT_NO_SECCOMP"], cfg["PROOT_WIDE_BINDS"] = no_seccomp, wide
            say(f"\n=== المحاولة: PROOT_NO_SECCOMP={no_seccomp}  wide_binds={wide} ===")
            outcome = run_variant(code, target)
            target.unlink(missing_ok=True)
            if outcome == "ok":
                MARKER.write_text(json.dumps({
                    "runner_version": runner.RUNNER_VERSION, "no_seccomp": no_seccomp,
                    "wide_binds": wide, "proot": shutil.which(cfg["PROOT"]),
                    "verified_at": time.strftime("%Y-%m-%d %H:%M:%S")}))
                say("\nنجح الفحص. تشغيل الأكواد للجميع جاهز.")
                return finish(True)
            if outcome == "unsafe":
                say("\nالعزل لا يخفي ملفات المشروع على هذا الجهاز. تشغيل الأكواد للطلاب سيبقى مقفلاً.")
                return finish(False)
        say("\nلم تنجح أي صيغة من proot على هذا الجهاز. تشغيل الأكواد للطلاب سيبقى مقفلاً بأمان.")
        return finish(False)
    finally:
        probe.unlink(missing_ok=True)
        target.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
