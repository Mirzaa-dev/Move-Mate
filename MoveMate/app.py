import os, re, secrets, functools
from flask import Flask, render_template, request, session, redirect, url_for, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, close_db, init_db

def create_app(db_path=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=db_path or os.path.join(os.path.dirname(__file__), "movemate.db"),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("PRODUCTION") == "1")
    init_db(app.config["DATABASE"]); app.teardown_appcontext(close_db)
    EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    @app.before_request
    def csrf():
        session.setdefault("csrf", secrets.token_hex(16))
        if request.method == "POST":
            t = request.form.get("csrf") or request.headers.get("X-CSRF")
            if not t or not secrets.compare_digest(t, session["csrf"]): abort(400)
    @app.context_processor
    def ctx(): return dict(csrf=session.get("csrf"), user=current_user())
    def current_user():
        uid = session.get("uid")
        return get_db().execute("SELECT id,name,email FROM users WHERE id=?", (uid,)).fetchone() if uid else None
    def login_required(f):
        @functools.wraps(f)
        def w(*a, **k):
            if not session.get("uid"): return redirect(url_for("login"))
            return f(*a, **k)
        return w
    def settings(uid): return get_db().execute("SELECT * FROM user_settings WHERE user_id=?", (uid,)).fetchone()

    @app.route("/")
    def index(): return render_template("index.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        err = None
        if request.method == "POST":
            n, e, p, c = (request.form.get(k, "").strip() for k in ("name", "email", "password", "confirm"))
            e = e.lower(); db = get_db()
            if not (n and e and p and c): err = "All fields are required."
            elif not EMAIL.match(e): err = "Enter a valid email address."
            elif len(p) < 8: err = "Password must be at least 8 characters."
            elif p != c: err = "Passwords do not match."
            elif db.execute("SELECT 1 FROM users WHERE email=?", (e,)).fetchone(): err = "Email already registered."
            else:
                uid = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)", (n, e, generate_password_hash(p))).lastrowid
                db.execute("INSERT INTO user_settings(user_id) VALUES(?)", (uid,))
                db.executemany("INSERT INTO routines(user_id,name,interval_min,duration_min,stretch_type) VALUES(?,?,?,?,?)", [(uid, "Office", 20, 2, "stand"), (uid, "Home Yoga", 30, 5, "floor"), (uid, "Coworking Space", 20, 2, "stand")]); db.commit()
                session.clear(); session["uid"] = uid; return redirect(url_for("dashboard"))
        return render_template("register.html", err=err), (400 if err else 200)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        err = None
        if request.method == "POST":
            u = get_db().execute("SELECT * FROM users WHERE email=?", (request.form.get("email", "").strip().lower(),)).fetchone()
            if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
                session.clear(); session["uid"] = u["id"]; session.permanent = bool(request.form.get("remember"))
                return redirect(url_for("dashboard"))
            err = "Invalid email or password."
        return render_template("login.html", err=err), (401 if err else 200)

    @app.route("/forgot")
    def forgot(): return render_template("forgot.html")

    @app.route("/logout", methods=["POST"])
    def logout(): session.clear(); return redirect(url_for("index"))

    def stats(uid):
        db = get_db(); s = settings(uid)
        b = db.execute("SELECT COUNT(*) c, COALESCE(SUM(minutes),0) m FROM completed_breaks WHERE user_id=? AND date(completed_at)=date('now')", (uid,)).fetchone()
        em = db.execute("SELECT COALESCE(SUM(e.minutes),0) FROM completed_exercises ce JOIN exercises e ON e.id=ce.exercise_id WHERE ce.user_id=? AND date(ce.completed_at)=date('now')", (uid,)).fetchone()[0]
        pct = min(100, round(100 * b["c"] / s["daily_goal"])) if s["daily_goal"] else 0
        return dict(done=b["c"], goal=s["daily_goal"], remaining=max(0, s["daily_goal"] - b["c"]), minutes=b["m"] + em, pct=pct)

    @app.route("/dashboard")
    @login_required
    def dashboard():
        db = get_db(); uid = session["uid"]
        recent = db.execute("SELECT 'Break' t, minutes||' min' d, completed_at at FROM completed_breaks WHERE user_id=? UNION ALL SELECT 'Exercise', e.name, ce.completed_at FROM completed_exercises ce JOIN exercises e ON e.id=ce.exercise_id WHERE ce.user_id=? ORDER BY at DESC LIMIT 5", (uid, uid)).fetchall()
        rec = db.execute("SELECT * FROM exercises ORDER BY RANDOM() LIMIT 3").fetchall()
        return render_template("dashboard.html", st=stats(uid), s=settings(uid), recent=recent, routines=db.execute("SELECT * FROM routines WHERE user_id=? ORDER BY id", (uid,)).fetchall())

    @app.route("/exercises")
    @login_required
    def exercises():
        rows = get_db().execute("SELECT * FROM exercises ORDER BY id").fetchall()
        cats = {}
        for r in rows: cats.setdefault(r["category"], []).append(r)
        return render_template("exercises.html", cats=cats)

    @app.post("/api/exercises/<int:eid>/complete")
    @login_required
    def complete_ex(eid):
        db = get_db()
        if not db.execute("SELECT 1 FROM exercises WHERE id=?", (eid,)).fetchone(): return jsonify(error="Not found"), 404
        db.execute("INSERT INTO completed_exercises(user_id,exercise_id) VALUES(?,?)", (session["uid"], eid)); db.commit()
        return jsonify(ok=True), 201

    @app.route("/timer")
    @login_required
    def timer(): return render_template("timer.html", s=settings(session["uid"]))

    @app.post("/api/breaks/complete")
    @login_required
    def complete_break():
        m = (request.get_json(silent=True) or {}).get("minutes")
        if not isinstance(m, int) or not 1 <= m <= 240: return jsonify(error="Invalid minutes"), 400
        db = get_db(); db.execute("INSERT INTO completed_breaks(user_id,minutes) VALUES(?,?)", (session["uid"], m)); db.commit()
        return jsonify(ok=True), 201

    @app.route("/progress")
    @login_required
    def progress(): return render_template("progress.html")

    @app.get("/api/progress")
    @login_required
    def api_progress():
        db = get_db(); u = session["uid"]
        days = db.execute("SELECT date(completed_at) d, COUNT(*) c FROM completed_breaks WHERE user_id=? AND date(completed_at)>=date('now','-6 days') GROUP BY d", (u,)).fetchall()
        cats = db.execute("SELECT e.category k, COUNT(*) c FROM completed_exercises ce JOIN exercises e ON e.id=ce.exercise_id WHERE ce.user_id=? GROUP BY e.category", (u,)).fetchall()
        tb = db.execute("SELECT COUNT(*) c, COALESCE(SUM(minutes),0) m FROM completed_breaks WHERE user_id=?", (u,)).fetchone()
        te = db.execute("SELECT COUNT(*) FROM completed_exercises WHERE user_id=?", (u,)).fetchone()[0]
        return jsonify(days={r["d"]: r["c"] for r in days}, categories={r["k"]: r["c"] for r in cats},
                       total_breaks=tb["c"], total_minutes=tb["m"], total_exercises=te, today=stats(u))

    @app.route("/settings")
    @login_required
    def settings_page(): return render_template("settings.html", s=settings(session["uid"]))

    def body(): return request.get_json(silent=True) or {}
    @app.post("/api/profile")
    @login_required
    def api_profile():
        d = body(); n = str(d.get("name", "")).strip(); e = str(d.get("email", "")).strip().lower(); db = get_db()
        if not n or not EMAIL.match(e): return jsonify(error="Valid name and email required"), 400
        if db.execute("SELECT 1 FROM users WHERE email=? AND id!=?", (e, session["uid"])).fetchone(): return jsonify(error="Email already in use"), 409
        db.execute("UPDATE users SET name=?, email=? WHERE id=?", (n, e, session["uid"])); db.commit(); return jsonify(ok=True)

    @app.post("/api/password")
    @login_required
    def api_password():
        d = body(); db = get_db(); u = db.execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
        if not check_password_hash(u["password_hash"], str(d.get("current", ""))): return jsonify(error="Current password is incorrect"), 403
        if len(str(d.get("new", ""))) < 8: return jsonify(error="New password must be at least 8 characters"), 400
        db.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(d["new"]), u["id"])); db.commit(); return jsonify(ok=True)

    @app.post("/api/settings")
    @login_required
    def api_settings():
        d = body()
        try: s = settings(session["uid"]); i, g_, du = int(d["interval_min"]), int(d.get("daily_goal", s["daily_goal"])), int(d.get("duration_min", s["duration_min"])); st = d.get("stretch_type", s["stretch_type"])
        except (KeyError, ValueError, TypeError): return jsonify(error="Invalid values"), 400
        if not (1 <= i <= 240 and 1 <= g_ <= 50 and 1 <= du <= 60 and st in ("stand", "floor")): return jsonify(error="Interval 1-240, goal 1-50"), 400
        db = get_db(); db.execute("UPDATE user_settings SET interval_min=?,daily_goal=?,reminders=?,sound=?,browser_notif=?,duration_min=?,stretch_type=? WHERE user_id=?",
            (i, g_, int(bool(d.get("reminders"))), int(bool(d.get("sound"))), int(bool(d.get("browser_notif"))), du, st, session["uid"])); db.commit()
        return jsonify(ok=True)
    @app.route("/profile")
    @login_required
    def profile(): return render_template("profile.html")

    @app.post("/api/routines")
    @login_required
    def add_routine():
        d = body(); n = str(d.get("name", "")).strip()
        try: i, du = int(d["interval_min"]), int(d["duration_min"])
        except (KeyError, ValueError, TypeError): return jsonify(error="Invalid values"), 400
        if not n or len(n) > 40 or not 1 <= i <= 240 or not 1 <= du <= 60 or d.get("stretch_type") not in ("stand", "floor"):
            return jsonify(error="Check name, interval (1-240) and duration (1-60)"), 400
        db = get_db(); db.execute("INSERT INTO routines(user_id,name,interval_min,duration_min,stretch_type) VALUES(?,?,?,?,?)", (session["uid"], n, i, du, d["stretch_type"])); db.commit()
        return jsonify(ok=True), 201

    @app.post("/api/routines/<int:rid>/delete")
    @login_required
    def del_routine(rid):
        db = get_db(); c = db.execute("DELETE FROM routines WHERE id=? AND user_id=?", (rid, session["uid"])).rowcount; db.commit()
        return (jsonify(ok=True), 200) if c else (jsonify(error="Not found"), 404)
    return app

if __name__ == "__main__":
    create_app().run(debug=os.environ.get("FLASK_DEBUG") == "1")
