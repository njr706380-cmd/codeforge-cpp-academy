import re
import shutil
import tempfile
import unittest

from app import create_app
from app.content.challenges import CHALLENGES
from app.content.challenges_more import OLD_SOLUTIONS
from app.content.lessons import LESSONS
from app.db import db_session


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


class ExtrasTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True, "EXEC_MODE": "off",
                               "ADMINS": frozenset({"ali"}),
                               "DATABASE_URL": f"sqlite:///{self.tmp}/t.db"})

    def tearDown(self):
        db_session.remove()
        self.app.extensions["db_engine"].dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def register(self, username):
        c = self.app.test_client()
        c.post("/register", data={
            "csrf_token": token(c, "/register"), "username": username,
            "display_name": username.title(), "password": "Passw0rd!x",
            "confirm": "Passw0rd!x"})
        return c

    def save_settings(self, admin, **fields):
        data = {"csrf_token": token(admin, "/admin/settings"), "pass_percent": "70",
                "reg_form": "1"}
        data.update(fields)
        return admin.post("/admin/settings", data=data)

    def test_registration_can_be_closed_and_reopened(self):
        admin = self.register("ali")
        self.save_settings(admin)                                   # checkbox absent: closed
        guest = self.app.test_client()
        self.assertEqual(guest.get("/register").status_code, 403)
        r = guest.post("/register", data={"username": "x1y2", "display_name": "X",
                                          "password": "Passw0rd!x", "confirm": "Passw0rd!x"})
        self.assertIn(r.status_code, (400, 403))
        self.save_settings(admin, allow_registration="1")           # reopen
        self.assertEqual(guest.get("/register").status_code, 200)

    def test_challenge_specs_are_consistent(self):
        seen = set()
        for c in CHALLENGES:
            key = (c["stage"], c["lesson"], c["title"])
            self.assertNotIn(key, seen)
            seen.add(key)
            self.assertLessEqual(c["lesson"], len(LESSONS[c["stage"]]))
            self.assertTrue(c["prompt"] and c["starter"] and c["tests"])
            for t in c["tests"]:
                self.assertTrue(t["expected"].strip())
            sol = c.get("solution") or OLD_SOLUTIONS.get(c["title"])
            self.assertTrue(sol and "int main" in sol, f"no solution for {c['title']}")

    def test_new_examples_have_unique_shapes(self):
        for stage, lessons in LESSONS.items():
            for l in lessons:
                for ex in l["body"]["examples"]:
                    if "expect" in ex:
                        self.assertTrue(ex["expect"].strip())
                        self.assertNotIn("expect_error", ex)


if __name__ == "__main__":
    unittest.main()
