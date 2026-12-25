import sqlite3
from flask import g, current_app
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS exercises(id INTEGER PRIMARY KEY, category TEXT, name TEXT, icon TEXT, minutes INTEGER, difficulty TEXT, steps TEXT, benefits TEXT);
CREATE TABLE IF NOT EXISTS completed_exercises(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, exercise_id INTEGER NOT NULL REFERENCES exercises(id), completed_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS completed_breaks(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, minutes INTEGER NOT NULL, completed_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS user_settings(user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE, interval_min INTEGER DEFAULT 45, daily_goal INTEGER DEFAULT 6, reminders INTEGER DEFAULT 1, sound INTEGER DEFAULT 1, browser_notif INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS routines(id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, name TEXT NOT NULL, interval_min INTEGER, duration_min INTEGER, stretch_type TEXT DEFAULT 'stand');
CREATE INDEX IF NOT EXISTS ix_cb ON completed_breaks(user_id, completed_at);
CREATE INDEX IF NOT EXISTS ix_ce ON completed_exercises(user_id, completed_at);
"""
SEED = [("Neck Stretches","bi-person","Side Neck Tilt",1,"Easy","Sit tall.|Tilt ear toward shoulder.|Hold 15s each side.","Relieves neck tension"),
("Shoulder Stretches","bi-arrows-expand","Shoulder Rolls",1,"Easy","Lift shoulders.|Roll back 10 times.|Roll forward 10 times.","Loosens shoulders"),
("Back Stretches","bi-align-center","Seated Spinal Twist",2,"Medium","Sit upright.|Twist gently right, hold 20s.|Repeat left.","Mobilizes the spine"),
("Wrist and Hand Exercises","bi-hand-index","Wrist Flexor Stretch",1,"Easy","Extend arm palm up.|Pull fingers back gently.|Hold 15s each hand.","Reduces typing strain"),
("Full Body Stretches","bi-person-arms-up","Standing Reach",3,"Medium","Stand up.|Reach arms overhead.|Lean side to side, 30s.","Boosts circulation"),
("Eye Relaxation","bi-eye","20-20-20 Rule",1,"Easy","Look 20 feet away.|Hold 20 seconds.|Blink slowly.","Reduces eye strain")]
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"]); g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db
def close_db(e=None):
    db = g.pop("db", None)
    if db: db.close()
def init_db(path):
    c = sqlite3.connect(path); c.executescript(SCHEMA)
    cols = [r[1] for r in c.execute('PRAGMA table_info(user_settings)')]
    if 'duration_min' not in cols: c.execute('ALTER TABLE user_settings ADD COLUMN duration_min INTEGER DEFAULT 2')
    if 'stretch_type' not in cols: c.execute("ALTER TABLE user_settings ADD COLUMN stretch_type TEXT DEFAULT 'stand'")
    if not c.execute("SELECT 1 FROM exercises").fetchone():
        c.executemany("INSERT INTO exercises(category,name,icon,minutes,difficulty,steps,benefits) VALUES(?,?,?,?,?,?,?)", SEED)
    c.commit(); c.close()
