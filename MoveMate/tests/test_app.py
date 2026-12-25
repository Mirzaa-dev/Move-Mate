import os, sys, tempfile, unittest, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
class T(unittest.TestCase):
    def setUp(self):
        self.f = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.f.close()
        self.c = create_app(self.f.name).test_client()
    def tearDown(self): os.unlink(self.f.name)
    def tok(self, path="/login"): return re.search(r'name="csrf" value="(\w+)"', self.c.get(path).text).group(1)
    def reg(self, e="a@b.co", p="password1", c=None):
        return self.c.post("/register", data=dict(csrf=self.tok("/register"), name="Ann", email=e, password=p, confirm=c or p))
    def test_register_ok(self): self.assertEqual(self.reg().status_code, 302)
    def test_bad_email(self): self.assertEqual(self.reg(e="bad").status_code, 400)
    def test_mismatch(self): self.assertEqual(self.reg(c="other123").status_code, 400)
    def test_duplicate(self): self.reg(); self.c.post("/logout", data=dict(csrf=self.tok("/dashboard"))); self.assertEqual(self.reg().status_code, 400)
    def test_login_invalid(self): self.assertEqual(self.c.post("/login", data=dict(csrf=self.tok(), email="x@y.z", password="nope")).status_code, 401)
    def test_redirect_unauth(self): self.assertEqual(self.c.get("/dashboard").status_code, 302)
    def test_csrf_blocks(self): self.assertEqual(self.c.post("/login", data={}).status_code, 400)
    def test_flow(self):
        self.reg(); h = {"X-CSRF": self.tok("/dashboard")}
        self.assertEqual(self.c.post("/api/exercises/1/complete", headers=h).status_code, 201)
        self.assertEqual(self.c.post("/api/breaks/complete", json={"minutes": 45}, headers=h).status_code, 201)
        d = self.c.get("/api/progress").get_json(); self.assertEqual((d["total_breaks"], d["total_exercises"], d["today"]["done"]), (1, 1, 1))
        self.assertEqual(self.c.post("/api/settings", json=dict(interval_min=30, daily_goal=4), headers=h).status_code, 200)
        for p in ("/dashboard", "/exercises", "/timer", "/progress", "/settings"): self.assertEqual(self.c.get(p).status_code, 200)
    def test_routines(self):
        self.reg(); h = {"X-CSRF": self.tok("/dashboard")}
        self.assertEqual(self.c.post("/api/routines", json=dict(name="Desk", interval_min=25, duration_min=3, stretch_type="stand"), headers=h).status_code, 201)
        self.assertEqual(self.c.post("/api/routines", json=dict(name="", interval_min=25, duration_min=3, stretch_type="stand"), headers=h).status_code, 400)
        self.assertIn("Desk", self.c.get("/dashboard").text)
        self.assertEqual(self.c.post("/api/routines/4/delete", headers=h).status_code, 200)
        self.assertEqual(self.c.post("/api/routines/4/delete", headers=h).status_code, 404)
        self.assertEqual(self.c.get("/profile").status_code, 200)
if __name__ == "__main__": unittest.main()
