"""Real-compiler tests. Slow on a phone, so opt-in: CODEFORGE_TEST_COMPILE=1"""
import os
import shutil
import subprocess
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.content.challenges import CHALLENGES
from app.content.challenges_more import OLD_SOLUTIONS
from app.content.lessons import LESSONS
from app.content.samples import SAMPLES
from app.routes.challenges import normalize
from app.services.runner import run_cpp
from config import Config

ENABLED = bool(os.environ.get("CODEFORGE_TEST_COMPILE"))


def _cfg(tmp):
    cfg = {k: getattr(Config, k) for k in dir(Config) if k.isupper()}
    cfg.update(TMP_DIR=Path(tmp), EXEC_TIMEOUT_SECONDS=2)
    return cfg


def _cxx():
    return shutil.which(Config.CXX) or shutil.which("g++")


def _programs():
    for s in SAMPLES:
        yield f"sample:{s['id']}", s["code"], bool(s.get("expect_error"))
    for stage, lessons in LESSONS.items():
        for l in lessons:
            for i, ex in enumerate(l["body"]["examples"]):
                if "int main" in ex["code"]:
                    yield f"lesson:{stage}.{l['number']}.{i}", ex["code"], bool(ex.get("expect_error"))


def _expected_examples():
    for stage, lessons in LESSONS.items():
        for l in lessons:
            for i, ex in enumerate(l["body"]["examples"]):
                if "expect" in ex:
                    yield f"lesson:{stage}.{l['number']}.{i}", ex["code"], ex.get("stdin", ""), ex["expect"]


def _compile_and_run(code, stdins):
    """Compiles once, runs once per stdin. Returns (error_or_None, [stdout, ...])."""
    with tempfile.TemporaryDirectory() as d:
        src, exe = os.path.join(d, "t.cpp"), os.path.join(d, "t")
        Path(src).write_text(code, encoding="utf-8")
        r = subprocess.run([_cxx(), "-std=c++17", src, "-o", exe],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            return r.stderr[:400], []
        outs = []
        for stdin in stdins:
            p = subprocess.run([exe], input=stdin, capture_output=True, text=True, timeout=10)
            outs.append(p.stdout)
        return None, outs


@unittest.skipUnless(ENABLED, "set CODEFORGE_TEST_COMPILE=1 to run")
class RealCompilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cfg = _cfg(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_hello(self):
        r = run_cpp('#include<iostream>\nusing namespace std;\nint main()\n{\n    cout << "Hello" << endl;\n    return 0;\n}\n', "", self.cfg)
        self.assertEqual(r["status"], "success")
        self.assertEqual(r["stdout"], "Hello\n")

    def test_compile_error(self):
        r = run_cpp("int main() { return }", "", self.cfg)
        self.assertEqual(r["status"], "compile_error")
        self.assertIn("main.cpp", r["compile_output"])

    def test_timeout(self):
        r = run_cpp("int main() { while (true) {} }", "", self.cfg)
        self.assertEqual(r["status"], "timeout")

    def test_stdin(self):
        code = ('#include<iostream>\nusing namespace std;\nint main()\n{\n    int a, b;\n'
                '    cin >> a >> b;\n    cout << a + b << endl;\n    return 0;\n}\n')
        r = run_cpp(code, "4 6", self.cfg)
        self.assertEqual(r["stdout"].strip(), "10")

    def test_all_shown_programs_compile(self):
        cxx = _cxx()
        self.assertTrue(cxx, "no C++ compiler")

        def check(item):
            name, code, expect_error = item
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "t.cpp")
                Path(path).write_text(code, encoding="utf-8")
                r = subprocess.run([cxx, "-std=c++17", "-fsyntax-only", path],
                                   capture_output=True, text=True, timeout=180)
            return name, expect_error, r.returncode, r.stderr

        with ThreadPoolExecutor(max_workers=2) as pool:
            for name, expect_error, rc, err in pool.map(check, list(_programs())):
                if expect_error:
                    self.assertNotEqual(rc, 0, f"{name} should fail to compile")
                else:
                    self.assertEqual(rc, 0, f"{name}: {err[:300]}")

    def test_examples_print_what_the_lesson_says(self):
        def check(item):
            name, code, stdin, expect = item
            err, outs = _compile_and_run(code, [stdin])
            return name, err, outs, expect

        with ThreadPoolExecutor(max_workers=2) as pool:
            for name, err, outs, expect in pool.map(check, list(_expected_examples())):
                self.assertIsNone(err, f"{name}: {err}")
                self.assertEqual(normalize(outs[0]), normalize(expect), name)

    def test_challenge_solutions_pass_their_own_tests(self):
        def check(c):
            sol = c.get("solution") or OLD_SOLUTIONS[c["title"]]
            err, outs = _compile_and_run(sol, [t["stdin"] for t in c["tests"]])
            return c, err, outs

        with ThreadPoolExecutor(max_workers=2) as pool:
            for c, err, outs in pool.map(check, CHALLENGES):
                self.assertIsNone(err, f"{c['title']}: {err}")
                for t, out in zip(c["tests"], outs):
                    self.assertEqual(normalize(out), normalize(t["expected"]),
                                     f"{c['title']} with stdin {t['stdin']!r}")


if __name__ == "__main__":
    unittest.main()
