import os
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from app import create_app
from app.content.samples import SAMPLES
from app.db import db_session


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


class PlaygroundTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True, "EXEC_MODE": "off",
                               "ADMINS": frozenset(),
                               "DATABASE_URL": f"sqlite:///{self.tmp}/t.db"})

    def tearDown(self):
        db_session.remove()
        self.app.extensions["db_engine"].dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def student(self):
        c = self.app.test_client()
        c.post("/register", data={
            "csrf_token": token(c, "/register"), "username": "ali",
            "display_name": "Ali", "password": "Passw0rd!x", "confirm": "Passw0rd!x"})
        return c

    def run_api(self, c, payload=None, **kw):
        tok = token(c, "/playground")
        return c.post("/api/run", json=payload, headers={"X-CSRF-Token": tok}, **kw)

    def test_page_requires_login_and_renders(self):
        self.assertEqual(self.app.test_client().get("/playground").status_code, 302)
        page = self.student().get("/playground").get_data(as_text=True)
        self.assertIn('id="editor"', page)
        self.assertIn("Hello, World!", page)

    def test_api_requires_csrf(self):
        self.assertEqual(self.student().post("/api/run", json={"code": "x"}).status_code, 400)

    def test_api_anonymous_is_401(self):
        c = self.app.test_client()
        r = c.post("/api/run", json={"code": "x"}, headers={"X-CSRF-Token": token(c, "/login")})
        self.assertEqual(r.status_code, 401)

    def test_api_bad_requests(self):
        c = self.student()
        self.assertEqual(self.run_api(c, {"code": 5}).status_code, 400)
        self.assertEqual(self.run_api(c, {"nope": "x"}).status_code, 400)

    def test_api_too_large(self):
        c = self.student()
        self.assertEqual(self.run_api(c, {"code": "a" * 20_001}).status_code, 413)
        self.assertEqual(self.run_api(c, {"code": "x", "stdin": "a" * 5000}).status_code, 413)

    def test_disabled_by_default(self):
        r = self.run_api(self.student(), {"code": "int main(){}"})
        self.assertEqual(r.status_code, 503)
        self.assertEqual(r.get_json()["status"], "disabled")

    def test_admin_mode_blocks_non_admin(self):
        self.app.config["EXEC_MODE"] = "admin"
        r = self.run_api(self.student(), {"code": "int main(){}"})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.get_json()["status"], "forbidden")

    def test_admin_mode_runs_unconfined_for_admin(self):
        self.app.config["EXEC_MODE"] = "admin"
        self.app.config["ADMINS"] = frozenset({"ali"})
        c = self.student()
        fake = {"status": "success", "stdout": "Hello\n", "stderr": "", "compile_output": "",
                "exit_code": 0, "message": "", "elapsed_ms": 5}
        with mock.patch("app.routes.playground.run_cpp", return_value=fake) as m:
            r = self.run_api(c, {"code": "int main(){}", "stdin": "5"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["ok"])
        self.assertEqual(m.call_args[0][1], "5")
        self.assertFalse(m.call_args[1]["sandbox"])

    def test_csp_allows_editor_styles_but_not_inline_scripts(self):
        csp = self.app.test_client().get("/").headers["Content-Security-Policy"]
        self.assertIn("style-src 'self' 'unsafe-inline'", csp)
        self.assertNotIn("script-src", csp)

    def test_samples_schema(self):
        ids = [s["id"] for s in SAMPLES]
        self.assertEqual(len(ids), len(set(ids)))
        for s in SAMPLES:
            self.assertTrue(s["title"] and "main" in s["code"])
            self.assertNotIn("std::", s["code"])
        self.assertTrue(any(s.get("expect_error") for s in SAMPLES))

    def test_samples_really_compile(self):
        if not os.environ.get("CODEFORGE_TEST_COMPILE"):
            self.skipTest("set CODEFORGE_TEST_COMPILE=1 to run compiler tests")
        cxx = shutil.which("clang++") or shutil.which("g++")
        for s in SAMPLES:
            with tempfile.TemporaryDirectory() as d:
                path = os.path.join(d, "s.cpp")
                with open(path, "w", encoding="utf-8") as f:
                    f.write(s["code"])
                r = subprocess.run([cxx, "-std=c++17", "-fsyntax-only", path],
                                   capture_output=True, text=True, timeout=120)
                if s.get("expect_error"):
                    self.assertNotEqual(r.returncode, 0, s["id"])
                else:
                    self.assertEqual(r.returncode, 0, f"{s['id']}: {r.stderr}")


if __name__ == "__main__":
    unittest.main()
