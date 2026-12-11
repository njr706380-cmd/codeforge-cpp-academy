"""Local C++ runner (see EXEC_MODE in config.py).

* unconfined (admin mode): limits protect the phone from accidents, but the
  program can read any file of the Termux user. Admin only.
* sandbox (everyone mode): compile and run inside proot with a private root
  directory. Home, the database and the secret key are NOT visible. proot is a
  path-translation tool, not a hardened security boundary, and it does not
  block the network. Use it for known students on a network you control.
"""
import os
import resource
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from pathlib import Path

RUNNER_VERSION = 3
_MB = 1024 * 1024
_BASE_BINDS = ("/system", "/apex", "/linkerconfig", "/dev")
_WIDE_BINDS = ("/system_ext", "/vendor", "/product", "/odm")


def _parallel():
    try:
        return max(1, int(os.environ.get("CODEFORGE_EXEC_PARALLEL", "2")))
    except ValueError:
        return 2


_slots = threading.BoundedSemaphore(_parallel())

_SIGNAL_HINTS = {
    "SIGSEGV": "وصول غير مسموح إلى الذاكرة (Segmentation fault).",
    "SIGFPE": "عملية حسابية غير صالحة مثل القسمة على صفر.",
    "SIGABRT": "أوقف البرنامج نفسه (مثل استثناء غير معالج أو نفاد الذاكرة).",
}


def _result(status, **kw):
    base = {"status": status, "stdout": "", "stderr": "", "compile_output": "",
            "exit_code": None, "message": "", "elapsed_ms": 0}
    base.update(kw)
    return base


def _clean_env(workdir):
    env = {"PATH": os.environ.get("PATH", ""), "HOME": workdir,
           "TMPDIR": workdir, "LANG": "C.UTF-8"}
    for key in ("PREFIX", "LD_LIBRARY_PATH"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env


def _sandbox_env(proot_tmp, no_seccomp):
    env = {"PATH": os.environ.get("PATH", ""), "HOME": "/", "TMPDIR": "/",
           "LANG": "C.UTF-8", "PROOT_TMP_DIR": proot_tmp}
    for key in ("PREFIX", "LD_LIBRARY_PATH"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    if no_seccomp:
        env["PROOT_NO_SECCOMP"] = "1"
    return env


def build_proot_cmd(proot, root, prefix, compile_phase, wide=False, exists=os.path.exists):
    """proot command prefix. Never binds HOME or /proc.

    During compilation the Termux prefix (compiler and headers) is visible;
    while the student's program runs, only Android system folders are.
    """
    cmd = [proot, "-r", str(root), "-w", "/", "--kill-on-exit"]
    for path in _BASE_BINDS + (_WIDE_BINDS if wide else ()):
        if exists(path):
            cmd += ["-b", path]
    if compile_phase:
        cmd += ["-b", f"{prefix}:{prefix}"]
    return cmd


def _limiter(cpu_seconds, fsize_bytes, data_bytes):
    def apply():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
        resource.setrlimit(resource.RLIMIT_FSIZE, (fsize_bytes, fsize_bytes))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if data_bytes:
            # RLIMIT_AS breaks Android's bionic loader, so RLIMIT_DATA is used.
            resource.setrlimit(resource.RLIMIT_DATA, (data_bytes, data_bytes))
    return apply


def _exec(cmd, workdir, env, stdin_bytes, timeout, cpu, fsize, data, tag):
    wd = Path(workdir)
    in_path, out_path, err_path = wd / f"{tag}.in", wd / f"{tag}.out", wd / f"{tag}.err"
    in_path.write_bytes(stdin_bytes)
    timed_out = False
    started = time.monotonic()
    # stdout/stderr go to files so RLIMIT_FSIZE caps runaway output.
    with open(in_path, "rb") as fin, open(out_path, "wb") as fout, open(err_path, "wb") as ferr:
        proc = subprocess.Popen(
            cmd, cwd=workdir, env=env, stdin=fin, stdout=fout, stderr=ferr,
            start_new_session=True, preexec_fn=_limiter(cpu, fsize, data))
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            proc.wait()
    return {"rc": proc.returncode, "out": out_path.read_bytes(),
            "err": err_path.read_bytes(), "timed_out": timed_out,
            "ms": int((time.monotonic() - started) * 1000)}


def run_cpp(code, stdin_text, cfg, sandbox=False):
    """Compile and run `code`. `cfg` is a dict-like config."""
    if not _slots.acquire(blocking=False):
        return _result("busy", message="المشغّل مشغول بتنفيذات أخرى. حاول بعد لحظات.")
    workdir = None
    try:
        base = Path(cfg["TMP_DIR"])
        base.mkdir(parents=True, exist_ok=True)
        workdir = tempfile.mkdtemp(prefix="run_", dir=str(base))
        os.chmod(workdir, 0o700)
        Path(workdir, "main.cpp").write_text(code, encoding="utf-8")

        max_out = int(cfg["EXEC_MAX_OUTPUT_BYTES"])
        ctimeout = int(cfg["EXEC_COMPILE_TIMEOUT_SECONDS"])
        timeout = int(cfg["EXEC_TIMEOUT_SECONDS"])
        prefix = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
        cxx = shutil.which(cfg["CXX"]) or cfg["CXX"]
        wide = bool(cfg.get("PROOT_WIDE_BINDS", False))

        if sandbox:
            proot = cfg.get("PROOT", "proot")
            proot_tmp = base / "proot_tmp"
            proot_tmp.mkdir(exist_ok=True)
            env = _sandbox_env(str(proot_tmp), cfg.get("PROOT_NO_SECCOMP", True))
            ctimeout *= 2  # proot slows the compiler down
            compile_cmd = build_proot_cmd(proot, workdir, prefix, True, wide) + [
                cxx, "-std=c++17", "-O1", "/main.cpp", "-o", "/prog"]
        else:
            env = _clean_env(workdir)
            compile_cmd = [cxx, "-std=c++17", "-O1", "main.cpp", "-o", "prog"]

        comp = _exec(compile_cmd, workdir, env, b"", ctimeout, ctimeout + 10,
                     64 * _MB, None, "compile")
        if comp["timed_out"]:
            return _result("timeout", message="استغرقت الترجمة وقتاً أطول من المسموح.",
                           elapsed_ms=comp["ms"])
        if comp["rc"] != 0:
            text = (comp["err"] + comp["out"]).decode("utf-8", "replace")
            text = text.replace("/main.cpp", "main.cpp")
            return _result("compile_error", compile_output=text[:8000],
                           exit_code=comp["rc"], elapsed_ms=comp["ms"])

        if sandbox:
            libdir = Path(workdir, "lib")
            libdir.mkdir(exist_ok=True)
            libcxx = Path(prefix, "lib", "libc++_shared.so")
            if libcxx.exists():
                shutil.copy2(libcxx, libdir / "libc++_shared.so")
            run_env = dict(env, LD_LIBRARY_PATH="/lib")
            run_cmd = build_proot_cmd(proot, workdir, prefix, False, wide) + ["/prog"]
        else:
            run_env = env
            run_cmd = ["./prog"]

        stdin_bytes = stdin_text.encode("utf-8")[: int(cfg["EXEC_MAX_STDIN_BYTES"])]
        data = int(cfg["EXEC_MEMORY_MB"]) * _MB
        run = _exec(run_cmd, workdir, run_env, stdin_bytes, timeout, timeout + 1,
                    max_out + 1, data, "run")

        stdout = run["out"][:max_out].decode("utf-8", "replace")
        stderr = run["err"][:max_out].decode("utf-8", "replace")
        rc = run["rc"]
        common = {"stdout": stdout, "stderr": stderr, "exit_code": rc,
                  "elapsed_ms": run["ms"]}

        if rc == -signal.SIGXFSZ or len(run["out"]) > max_out or len(run["err"]) > max_out:
            return _result("output_limit",
                           message="تجاوز الناتج الحد المسموح، فأُوقف البرنامج.", **common)
        if run["timed_out"] or rc in (-signal.SIGXCPU, -signal.SIGKILL):
            return _result("timeout",
                           message=f"تجاوز البرنامج الوقت المسموح ({timeout} ثوانٍ) أو الموارد المسموحة.",
                           **common)
        if rc == 0:
            return _result("success", **common)
        if rc < 0:
            try:
                name = signal.Signals(-rc).name
            except ValueError:
                name = f"signal {-rc}"
            message = f"انتهى البرنامج بإشارة {name}. {_SIGNAL_HINTS.get(name, '')}".strip()
        else:
            message = f"انتهى البرنامج برمز خروج {rc}."
        return _result("runtime_error", message=message, **common)
    except OSError as exc:
        return _result("error", message=f"تعذّر تشغيل المترجم أو proot: {exc}")
    finally:
        if workdir:
            shutil.rmtree(workdir, ignore_errors=True)
        _slots.release()
