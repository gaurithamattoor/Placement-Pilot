import json
import sqlite3
from datetime import datetime

DB_PATH = "placementpilot.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT,
                analysis_json TEXT,
                plan_json TEXT,
                status TEXT,
                mentor_comment TEXT,
                created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_id INTEGER,
                week INTEGER,
                goal TEXT,
                done INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_id INTEGER,
                checkin_json TEXT,
                created_at TEXT
            );
            """
        )


def _now():
    return datetime.now().strftime("%d %b %Y, %H:%M")


def _insert_goals(c, plan_id, plan):
    for idx, week in enumerate(plan.get("weeks", []), start=1):
        try:
            week_no = int(week.get("week", idx))
        except (TypeError, ValueError):
            week_no = idx
        for g in week.get("goals", []):
            text = g.get("goal", "") if isinstance(g, dict) else str(g)
            c.execute(
                "INSERT INTO goals (plan_id, week, goal, done) VALUES (?, ?, ?, 0)",
                (plan_id, week_no, text),
            )


def save_plan(student: str, analysis: dict, plan: dict) -> int:
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO plans (student, analysis_json, plan_json, status, mentor_comment, created_at) "
            "VALUES (?, ?, ?, 'DRAFT', '', ?)",
            (student, json.dumps(analysis), json.dumps(plan), _now()),
        )
        plan_id = cur.lastrowid
        _insert_goals(c, plan_id, plan)
    return plan_id


def update_plan(plan_id: int, plan: dict, mentor_comment: str = ""):
    """Replace the plan (after mentor-requested regeneration) and reset to DRAFT."""
    with _conn() as c:
        c.execute(
            "UPDATE plans SET plan_json = ?, status = 'DRAFT', mentor_comment = ? WHERE id = ?",
            (json.dumps(plan), mentor_comment, plan_id),
        )
        c.execute("DELETE FROM goals WHERE plan_id = ?", (plan_id,))
        _insert_goals(c, plan_id, plan)


def list_plans():
    with _conn() as c:
        rows = c.execute(
            "SELECT id, student, status, created_at FROM plans ORDER BY id DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def get_plan(plan_id: int):
    with _conn() as c:
        row = c.execute("SELECT * FROM plans WHERE id = ?", (plan_id,)).fetchone()
    if row is None:
        return None
    return {
        "id": row["id"],
        "student": row["student"],
        "analysis": json.loads(row["analysis_json"]),
        "plan": json.loads(row["plan_json"]),
        "status": row["status"],
        "mentor_comment": row["mentor_comment"] or "",
        "created_at": row["created_at"],
    }


def set_status(plan_id: int, status: str, comment: str = ""):
    with _conn() as c:
        c.execute(
            "UPDATE plans SET status = ?, mentor_comment = ? WHERE id = ?",
            (status, comment, plan_id),
        )


def get_goals(plan_id: int):
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM goals WHERE plan_id = ? ORDER BY week, id", (plan_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def set_goal_done(goal_id: int, done: bool):
    with _conn() as c:
        c.execute("UPDATE goals SET done = ? WHERE id = ?", (1 if done else 0, goal_id))


def save_checkin(plan_id: int, checkin: dict):
    with _conn() as c:
        c.execute(
            "INSERT INTO checkins (plan_id, checkin_json, created_at) VALUES (?, ?, ?)",
            (plan_id, json.dumps(checkin), _now()),
        )


def get_checkins(plan_id: int):
    with _conn() as c:
        rows = c.execute(
            "SELECT * FROM checkins WHERE plan_id = ? ORDER BY id DESC", (plan_id,)
        ).fetchall()
    return [{"created_at": r["created_at"], **json.loads(r["checkin_json"])} for r in rows]