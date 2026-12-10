import re
import shutil
import tempfile
import unittest

from sqlalchemy import select

from app import create_app
from app.db import db_session
from app.models import User


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True,
                               "DATABASE_URL": f"sqlite:///{self.tmp}/t.db"})

    def tearDown(self):
        db_session.remove()
        self.app.extensions["db_engine"].dispose()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def register(self, c, username="ali", name="Ali", pw="Passw0rd!x", confirm=None):
        return c.post("/register", data={
            "csrf_token": token(c, "/register"), "username": username,
            "display_name": name, "password": pw,
            "confirm": pw if confirm is None else confirm})

    def login(self, c, username, pw, extra=None):
        data = {"csrf_token": token(c, "/login"), "username": username, "password": pw}
        data.update(extra or {})
        return c.post("/login", data=data)

    def test_register_and_profile(self):
        c = self.app.test_client()
        r = self.register(c)
        self.assertEqual(r.status_code, 302)
        self.assertIn("Ali", c.get("/profile").get_data(as_text=True))

    def test_post_without_csrf_rejected(self):
        c = self.app.test_client()
        r = c.post("/register", data={"username": "x1y", "password": "Passw0rd!x"})
        self.assertEqual(r.status_code, 400)

    def test_duplicate_username_case_insensitive(self):
        self.register(self.app.test_client())
        r = self.register(self.app.test_client(), username="ALI", name="Other")
        self.assertEqual(r.status_code, 400)

    def test_weak_or_mismatched_password(self):
        c = self.app.test_client()
        self.assertEqual(self.register(c, pw="short").status_code, 400)
        self.assertEqual(self.register(c, pw="Passw0rd!x", confirm="different1").status_code, 400)

    def test_password_is_hashed(self):
        self.register(self.app.test_client())
        with self.app.app_context():
            u = db_session.scalar(select(User).where(User.username == "ali"))
            self.assertTrue(u.password_hash.startswith("scrypt:"))
            self.assertNotIn("Passw0rd!x", u.password_hash)

    def test_login_wrong_and_right(self):
        self.register(self.app.test_client())
        c = self.app.test_client()
        self.assertEqual(self.login(c, "ali", "wrong-password").status_code, 401)
        self.assertEqual(self.login(c, "nobody", "wrong-password").status_code, 401)
        self.assertEqual(self.login(c, "ali", "Passw0rd!x").status_code, 302)

    def test_profile_requires_login(self):
        r = self.app.test_client().get("/profile")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    def test_users_are_isolated(self):
        a, b = self.app.test_client(), self.app.test_client()
        self.register(a, "alice", "AliceName")
        self.register(b, "bobby", "BobbyName")
        pa = a.get("/profile").get_data(as_text=True)
        self.assertIn("AliceName", pa)
        self.assertNotIn("BobbyName", pa)

    def test_logout_post_only_and_ends_session(self):
        c = self.app.test_client()
        self.register(c)
        self.assertEqual(c.get("/logout").status_code, 405)
        c.post("/logout", data={"csrf_token": token(c, "/profile")})
        self.assertEqual(c.get("/profile").status_code, 302)

    def test_login_rate_limit(self):
        self.register(self.app.test_client())
        c = self.app.test_client()
        for _ in range(5):
            self.assertEqual(self.login(c, "ali", "bad-password").status_code, 401)
        self.assertEqual(self.login(c, "ali", "Passw0rd!x").status_code, 429)

    def test_no_open_redirect(self):
        self.register(self.app.test_client())
        c = self.app.test_client()
        r = self.login(c, "ali", "Passw0rd!x", {"next": "https://evil.example"})
        self.assertTrue(r.headers["Location"].endswith("/profile"))


if __name__ == "__main__":
    unittest.main()
