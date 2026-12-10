import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from sqlalchemy import func, select

from app import create_app
from app.content.challenges import CHALLENGES
from app.db import db_session
from app.models import (Achievement, CodingChallenge, CodingSubmission, Lesson,
                        LessonProgress, Quiz, QuizAttempt, Stage, User)
from app.routes.challenges import normalize
from app.services import execution
from app.services.runner import RUNNER_VERSION, build_proot_cmd


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def ok_result(stdout):
    return {"status": "success", "stdout": stdout, "stderr": "", "compile_output": "",
            "exit_code": 0, "message": "", "elapsed_ms": 1}


class PureTests(unittest.TestCase):
    def test_proot_command_never_exposes_home_or_proc(self):
        prefix = "/data/data/com.termux/files/usr"
        compile_cmd = build_proot_cmd("proot", "/x/run_1", prefix, True, exists=lambda p: True)
        run_cmd = build_proot_cmd("proot", "/x/run_1", prefix, False, exists=lambda p: True)
        for cmd in (compile_cmd, run_cmd):
            joined = " ".join(cmd)
            self.assertNotIn("/proc", joined)
            self.assertNotIn("/home", joined)
            self.assertIn("--kill-on-exit", cmd)
        self.assertIn(f"{prefix}:{prefix}", compile_cmd)
        self.assertNotIn(f"{prefix}:{prefix}", run_cmd)

    def test_normalize(self):
        self.assertEqual(normalize("a  \nb\n\n\n"), ["a", "b"])
        self.assertEqual(normalize("a\r\nb"), ["a", "b"])
        self.assertNotEqual(normalize("a b"), normalize("a  b"))


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.marker = Path(self.tmp) / "marker.json"
        self.app = create_app({"TESTING": True, "EXEC_MODE": "off", "ADMINS": frozenset(),
                               "PROOT": sys.executable,
                               "DATABASE_URL": f"sqlite:///{self.tmp}/t.db"})

    def tearDown(self):
        db_session.remove()
        self.app.extensions["db_engine"].dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def student(self, username="ali"):
        c = self.app.test_client()
        c.post("/register", data={
            "csrf_token": token(c, "/register"), "username": username,
            "display_name": username.title(), "password": "Passw0rd!x",
            "confirm": "Passw0rd!x"})
        return c

    def unlock_everything(self, username="ali"):
        with self.app.app_context():
            user = db_session.scalar(select(User).where(User.username == username))
            for les in db_session.scalars(select(Lesson)):
                db_session.add(LessonProgress(user_id=user.id, lesson_id=les.id))
            for q in db_session.scalars(select(Quiz)):
                db_session.add(QuizAttempt(user_id=user.id, quiz_id=q.id,
                                           score_percent=100, passed=True))
            db_session.commit()

    def verify_sandbox(self):
        self.marker.write_text(json.dumps({"runner_version": RUNNER_VERSION}))
        return mock.patch.object(execution, "MARKER", self.marker)

    def challenge_id(self, stage_no, lesson_no):
        with self.app.app_context():
            return db_session.scalar(
                select(CodingChallenge.id).join(Lesson, Lesson.id == CodingChallenge.lesson_id)
                .join(Stage, Stage.id == Lesson.stage_id)
                .where(Stage.number == stage_no, Lesson.number == lesson_no))

    def submit(self, c, cid, code="x"):
        return c.post(f"/api/challenge/{cid}/submit", json={"code": code},
                      headers={"X-CSRF-Token": token(c, "/dashboard")})

    # ---- execution policy
    def test_exec_state_modes(self):
        user = SimpleNamespace(username="ali")
        with self.app.app_context():
            self.app.config["EXEC_MODE"] = "off"
            self.assertFalse(execution.exec_state(user)[0])
            self.app.config["EXEC_MODE"] = "admin"
            self.assertFalse(execution.exec_state(user)[0])
            self.app.config["ADMINS"] = frozenset({"ali"})
            self.assertTrue(execution.exec_state(user)[0])
            self.app.config["EXEC_MODE"] = "everyone"
            with mock.patch.object(execution, "MARKER", self.marker):
                self.assertFalse(execution.exec_state(user)[0])   # not verified yet
            with self.verify_sandbox():
                self.assertTrue(execution.exec_state(SimpleNamespace(username="bob"))[0])
            self.marker.write_text(json.dumps({"runner_version": RUNNER_VERSION - 1}))
            with mock.patch.object(execution, "MARKER", self.marker):
                self.assertFalse(execution.exec_state(user)[0])   # stale check

    def test_everyone_mode_uses_the_sandbox(self):
        self.app.config["EXEC_MODE"] = "everyone"
        c = self.student("bobby")
        with self.verify_sandbox(), mock.patch(
                "app.routes.playground.run_cpp", return_value=ok_result("hi\n")) as m:
            tok = token(c, "/playground")
            r = c.post("/api/run", json={"code": "int main(){}"}, headers={"X-CSRF-Token": tok})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(m.call_args[1]["sandbox"])

    def test_everyone_mode_refused_until_verified(self):
        self.app.config["EXEC_MODE"] = "everyone"
        c = self.student("bobby")
        with mock.patch.object(execution, "MARKER", self.marker):
            tok = token(c, "/playground")
            r = c.post("/api/run", json={"code": "int main(){}"}, headers={"X-CSRF-Token": tok})
        self.assertEqual(r.status_code, 403)

    # ---- challenges
    def test_challenges_seeded(self):
        with self.app.app_context():
            n = db_session.scalar(select(func.count()).select_from(CodingChallenge))
        self.assertEqual(n, len(CHALLENGES))

    def test_challenge_page_locked_then_open(self):
        c = self.student()
        cid = self.challenge_id(5, 2)
        self.assertEqual(c.get(f"/challenge/{cid}").status_code, 302)
        self.unlock_everything()
        self.assertEqual(c.get(f"/challenge/{cid}").status_code, 200)

    def test_submit_pass_fail_and_storage(self):
        self.app.config["EXEC_MODE"] = "everyone"
        c = self.student()
        self.unlock_everything()
        cid = self.challenge_id(5, 2)

        def good(code, stdin, cfg, sandbox=False):
            return ok_result(f"{sum(int(x) for x in stdin.split())}\n")

        def bad(code, stdin, cfg, sandbox=False):
            return ok_result("0\n")

        with self.verify_sandbox():
            with mock.patch("app.routes.challenges.run_cpp", side_effect=bad):
                r = self.submit(c, cid, "bad code").get_json()
            self.assertFalse(r["passed"])
            self.assertEqual(r["results"][0]["expected"], "10")

            with mock.patch("app.routes.challenges.run_cpp", side_effect=good):
                r = self.submit(c, cid, "good code").get_json()
            self.assertTrue(r["passed"])
            self.assertEqual(len(r["results"]), 3)

            with mock.patch("app.routes.challenges.run_cpp", return_value={
                    **ok_result(""), "status": "compile_error", "compile_output": "main.cpp:1: boom"}):
                r = self.submit(c, cid, "broken").get_json()
            self.assertFalse(r["passed"])
            self.assertIn("boom", r["results"][0]["detail"])

        with self.app.app_context():
            subs = db_session.scalars(select(CodingSubmission)).all()
            self.assertEqual([s.passed for s in subs], [False, True, False])
            self.assertTrue(all(len(s.code_sha256) == 64 for s in subs))
            self.assertFalse(hasattr(CodingSubmission, "code"))
            codes = set(db_session.scalars(select(Achievement.code)))
            self.assertIn("first_challenge", codes)
        self.assertIn("1", c.get("/profile").get_data(as_text=True))

    def test_submit_guards(self):
        c = self.student()
        self.unlock_everything()
        cid = self.challenge_id(5, 2)
        self.assertEqual(self.submit(c, cid).status_code, 503)          # mode off
        anon = self.app.test_client()
        r = anon.post(f"/api/challenge/{cid}/submit", json={"code": "x"},
                      headers={"X-CSRF-Token": token(anon, "/login")})
        self.assertEqual(r.status_code, 401)


if __name__ == "__main__":
    unittest.main()
