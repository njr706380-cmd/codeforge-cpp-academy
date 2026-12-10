import json
import re
import shutil
import tempfile
import unittest

from sqlalchemy import func, select

from app import create_app
from app.content.lessons import LESSONS
from app.content.quizzes import QUIZZES
from app.content.seed import sync_content
from app.db import db_session
from app.models import (Achievement, Lesson, LessonProgress, Quiz, QuizAttempt,
                        QuizQuestion, Stage)

TOTAL = sum(len(v) for v in LESSONS.values())


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True,
                               "DATABASE_URL": f"sqlite:///{self.tmp}/t.db",
                               "ADMINS": frozenset({"ali"})})

    def tearDown(self):
        db_session.remove()
        self.app.extensions["db_engine"].dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------------- helpers
    def student(self, username="ali"):
        c = self.app.test_client()
        c.post("/register", data={
            "csrf_token": token(c, "/register"), "username": username,
            "display_name": username.title(), "password": "Passw0rd!x",
            "confirm": "Passw0rd!x"})
        return c

    def complete(self, c, s, l):
        return c.post(f"/learn/{s}/{l}/complete",
                      data={"csrf_token": token(c, "/dashboard")})

    def answers(self, stage_no, wrong=0):
        with self.app.app_context():
            quiz = db_session.scalar(select(Quiz).join(Stage, Stage.id == Quiz.stage_id)
                                     .where(Stage.number == stage_no))
            qs = db_session.scalars(select(QuizQuestion).where(
                QuizQuestion.quiz_id == quiz.id).order_by(QuizQuestion.position)).all()
            out = {}
            for i, q in enumerate(qs):
                right = json.loads(q.correct_json)
                n = len(json.loads(q.options_json))
                out[f"q{q.id}"] = str((right + 1) % n if i < wrong else right)
            return out

    def submit_quiz(self, c, stage_no, wrong=0):
        data = self.answers(stage_no, wrong)
        data["csrf_token"] = token(c, "/dashboard")
        return c.post(f"/quiz/{stage_no}/submit", data=data)

    def finish_stage(self, c, stage_no):
        for l in range(1, len(LESSONS[stage_no]) + 1):
            self.complete(c, stage_no, l)
        return self.submit_quiz(c, stage_no)

    def count(self, model):
        with self.app.app_context():
            return db_session.scalar(select(func.count()).select_from(model))

    # ---------------- content
    def test_lesson_content_schema(self):
        required = ["explanation", "terms", "analogy", "examples",
                    "mistakes", "summary", "review"]
        self.assertEqual(sorted(LESSONS), list(range(1, len(LESSONS) + 1)))
        for stage_no, lessons in LESSONS.items():
            self.assertEqual([l["number"] for l in lessons], list(range(1, len(lessons) + 1)))
            for l in lessons:
                body = l["body"]
                for key in required:
                    self.assertTrue(body.get(key), f"{stage_no}.{l['number']} missing {key}")
                self.assertGreaterEqual(len(body["explanation"]), 3)
                for t in body["terms"]:
                    self.assertEqual(len(t), 2)
                for ex in body["examples"]:
                    self.assertTrue(ex["code"] and ex["lines"] and ex["title"])
                    for ln in ex["lines"]:
                        self.assertEqual(len(ln), 2)
                    self.assertNotIn("std::", ex["code"], "use 'using namespace std;' style")
                for r in body["review"]:
                    self.assertEqual(len(r), 2)

    def test_quiz_content_schema(self):
        self.assertEqual(sorted(QUIZZES), sorted(LESSONS))
        for stage_no, spec in QUIZZES.items():
            self.assertGreaterEqual(len(spec["questions"]), 4)
            for q in spec["questions"]:
                self.assertIn(q["kind"], {"mcq", "tf", "trace", "debug"})
                self.assertGreaterEqual(len(q["options"]), 2)
                self.assertTrue(0 <= q["correct"] < len(q["options"]))
                self.assertTrue(q["prompt"] and q["explanation"])

    def test_seed_is_idempotent(self):
        with self.app.app_context():
            before = [db_session.scalar(select(func.count()).select_from(m))
                      for m in (Stage, Lesson, Quiz, QuizQuestion)]
            sync_content()
            after = [db_session.scalar(select(func.count()).select_from(m))
                     for m in (Stage, Lesson, Quiz, QuizQuestion)]
        self.assertEqual(before, after)
        self.assertEqual(before, [23, TOTAL, len(QUIZZES),
                                  sum(len(v["questions"]) for v in QUIZZES.values())])

    # ---------------- access and unlocking
    def test_login_required(self):
        c = self.app.test_client()
        for url in ("/dashboard", "/stage/1", "/learn/1/1", "/quiz/1"):
            self.assertEqual(c.get(url).status_code, 302, url)

    def test_complete_requires_csrf(self):
        c = self.student()
        self.assertEqual(c.post("/learn/1/1/complete").status_code, 400)

    def test_sequential_unlock(self):
        c = self.student()
        self.assertEqual(c.get("/learn/1/2").status_code, 302)
        self.assertEqual(c.get("/learn/1/1").status_code, 200)
        self.complete(c, 1, 1)
        self.assertEqual(c.get("/learn/1/2").status_code, 200)
        self.complete(c, 1, 3)  # out of order: rejected
        self.assertEqual(self.count(LessonProgress), 1)

    def test_complete_is_idempotent(self):
        c = self.student()
        self.complete(c, 1, 1)
        self.complete(c, 1, 1)
        self.assertEqual(self.count(LessonProgress), 1)

    def test_quiz_locked_until_lessons_done(self):
        c = self.student()
        self.assertEqual(c.get("/quiz/1").status_code, 302)
        for l in range(1, 5):
            self.complete(c, 1, l)
        self.assertEqual(c.get("/quiz/1").status_code, 200)

    def test_failed_quiz_keeps_progress_and_blocks_next_stage(self):
        c = self.student()
        for l in range(1, 5):
            self.complete(c, 1, l)
        r = self.submit_quiz(c, 1, wrong=5)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.count(LessonProgress), 4)
        self.assertEqual(self.count(QuizAttempt), 1)
        self.assertEqual(c.get("/stage/2").status_code, 302)
        self.assertEqual(c.get("/quiz/1").status_code, 200)  # can retry

    def test_passed_quiz_unlocks_next_stage(self):
        c = self.student()
        self.assertEqual(self.finish_stage(c, 1).status_code, 200)
        self.assertEqual(c.get("/stage/2").status_code, 200)
        self.assertEqual(c.get("/learn/2/1").status_code, 200)

    def test_pass_percent_setting(self):
        c = self.student("ali")  # admin
        for l in range(1, 5):
            self.complete(c, 1, l)
        c.post("/admin/settings", data={"csrf_token": token(c, "/admin/settings"),
                                        "pass_percent": "85"})
        self.submit_quiz(c, 1, wrong=1)           # 80% < 85%
        self.assertEqual(c.get("/stage/2").status_code, 302)
        c.post("/admin/settings", data={"csrf_token": token(c, "/admin/settings"),
                                        "pass_percent": "70"})
        self.submit_quiz(c, 1, wrong=1)           # 80% >= 70%
        self.assertEqual(c.get("/stage/2").status_code, 200)

    def test_admin_settings_hidden_from_students(self):
        admin, other = self.student("ali"), self.student("bobby")
        self.assertEqual(admin.get("/admin/settings").status_code, 200)
        self.assertEqual(other.get("/admin/settings").status_code, 404)
        self.assertEqual(self.app.test_client().get("/admin/settings").status_code, 302)

    # ---------------- persistence, isolation, achievements
    def test_progress_persists_across_sessions(self):
        c = self.student()
        self.complete(c, 1, 1)
        c.post("/logout", data={"csrf_token": token(c, "/dashboard")})
        c2 = self.app.test_client()
        c2.post("/login", data={"csrf_token": token(c2, "/login"),
                                "username": "ali", "password": "Passw0rd!x"})
        pct = 1 * 100 // TOTAL
        self.assertIn(f'value="{pct}" max="100"', c2.get("/dashboard").get_data(as_text=True))
        self.assertEqual(c2.get("/learn/1/2").status_code, 200)

    def test_students_are_isolated(self):
        a, b = self.student("alice"), self.student("bobby")
        self.complete(a, 1, 1)
        pct = 1 * 100 // TOTAL
        self.assertIn(f'value="{pct}" max="100"', a.get("/dashboard").get_data(as_text=True))
        self.assertIn('value="0" max="100"', b.get("/dashboard").get_data(as_text=True))
        self.assertEqual(b.get("/learn/1/2").status_code, 302)

    def test_achievements_awarded_once(self):
        c = self.student()
        self.complete(c, 1, 1)
        self.assertEqual(self.count(Achievement), 1)
        self.complete(c, 1, 1)
        self.assertEqual(self.count(Achievement), 1)
        for l in range(2, 5):
            self.complete(c, 1, l)
        self.submit_quiz(c, 1)
        with self.app.app_context():
            codes = set(db_session.scalars(select(Achievement.code)))
        self.assertTrue({"first_lesson", "first_quiz", "perfect_quiz", "stage_1_done"} <= codes)
        self.assertIn("🏆", c.get("/profile").get_data(as_text=True))

    def test_whole_curriculum_flow(self):
        c = self.student()
        for stage_no in sorted(LESSONS):
            for l in range(1, len(LESSONS[stage_no]) + 1):
                self.assertEqual(c.get(f"/learn/{stage_no}/{l}").status_code, 200,
                                 f"{stage_no}.{l}")
                self.complete(c, stage_no, l)
            self.submit_quiz(c, stage_no)
        self.assertIn('value="100" max="100"', c.get("/dashboard").get_data(as_text=True))
        for url in ("/", "/path", "/profile", "/playground", "/stage/5"):
            self.assertEqual(c.get(url).status_code, 200, url)


if __name__ == "__main__":
    unittest.main()
