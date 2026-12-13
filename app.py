"""
Student check-in board backend.
This is the "server" — it runs Python, talks to the database,
and sends HTML back to the browser.

WHERE is the data stored? That's decided by config.py (the feature
switch). The SQL below is the SAME either way — only the storage
location changes. That's the whole lesson of this commit: your data can
move to the cloud without your SQL changing.
"""
from flask import Flask, render_template, request, redirect
from datetime import date, timedelta
import calendar
from pathlib import Path
import random
import sqlite3

import config

app = Flask(__name__)

# Local file path (used only when the switch is OFF / no Turso secrets).
LOCAL_DB = Path(__file__).resolve().parent / config.LOCAL_DB_FILE

# When using Turso, connect over HTTP.
_turso = None
if config.USE_TURSO:
    import turso_serverless
    _turso = turso_serverless.connect(
        config.TURSO_DATABASE_URL,
        auth_token=config.TURSO_AUTH_TOKEN,
    )


def run(sql, params=()):
    """Run one SQL command against whichever database the switch picked.

    Returns a list of rows. Each row can be read by column name, e.g.
    row["name"], so the rest of the code looks the same for both
    databases.
    """
    if config.USE_TURSO:
        cursor = _turso.execute(sql, params)
        rows = []
        if cursor.description:
            columns = [column[0] for column in cursor.description]
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        _turso.commit()
        return rows
    else:
        conn = sqlite3.connect(LOCAL_DB)
        conn.row_factory = sqlite3.Row  # lets us use column names
        cur = conn.execute(sql, params)
        rows = [dict(r) for r in cur.fetchall()]
        conn.commit()
        conn.close()
        return rows


def setup():
    # Make the tables the first time. New tables start empty.
    run("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    """)
    run("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            message TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)


setup()


@app.route("/")
def home():
    students = run("SELECT id, name FROM students ORDER BY name")
    rows = run("""
        SELECT students.name, checkins.message, checkins.created_at
        FROM checkins
        JOIN students ON checkins.student_id = students.id
        ORDER BY checkins.created_at DESC, checkins.id DESC
    """)
    counts = {
        row["created_at"]: row["n"]
        for row in run(
            "SELECT created_at, COUNT(*) AS n FROM checkins GROUP BY created_at"
        )
    }

    today = date.today()
    weeks = calendar.Calendar(firstweekday=6).monthdayscalendar(
        today.year, today.month
    )
    calendar_days = []
    for week in weeks:
        days = []
        for day in week:
            count = (
                counts.get(date(today.year, today.month, day).isoformat(), 0)
                if day else 0
            )
            color = ""
            if count:
                if count >= len(students):
                    color = "#8fd19e"
                else:
                    color = "#ffe680" if count == 1 else "#f5c542"
            days.append({"number": day, "count": count, "color": color})
        calendar_days.append(days)

    return render_template(
        "index.html",
        checkins=rows,
        students=students,
        weeks=calendar_days,
        month_name=today.strftime("%B %Y"),
        today=today.isoformat(),
    )


@app.route("/add_student", methods=["POST"])
def add_student():
    name = request.form.get("name", "").strip()
    if name:
        run("INSERT INTO students (name) VALUES (?)", (name,))
    return redirect("/")


@app.route("/checkin", methods=["POST"])
def checkin():
    student_id = request.form.get("student_id", "").strip()
    message = request.form.get("message", "").strip()
    if not student_id or not run("SELECT id FROM students WHERE id = ?", (student_id,)):
        return "Choose a valid student.", 400

    checkin_date = date.today()
    selected_date = request.form.get("checkin_date", "").strip()
    if selected_date:
        try:
            checkin_date = date.fromisoformat(selected_date)
        except ValueError:
            return "Choose a valid date.", 400
        if checkin_date > date.today():
            return "Check-ins cannot be filed for a future date.", 400

    run(
        "INSERT INTO checkins (student_id, message, created_at) VALUES (?, ?, ?)",
        (student_id, message, checkin_date.isoformat()),
    )
    return redirect("/")


@app.route("/addsample", methods=["POST"])
def add_sample():
    names = ("I K", "S A")
    for name in names:
        if not run("SELECT id FROM students WHERE name = ?", (name,)):
            run("INSERT INTO students (name) VALUES (?)", (name,))

    students = {
        row["name"]: row["id"]
        for row in run("SELECT id, name FROM students WHERE name IN (?, ?)", names)
    }
    daily_counts = [0, 0, 1, 1, 1, 2, 2]
    random.shuffle(daily_counts)
    for days_ago, count in enumerate(daily_counts):
        created_at = (date.today() - timedelta(days=days_ago)).isoformat()
        present = list(names)
        random.shuffle(present)
        for name in present[:count]:
            if not run(
                "SELECT id FROM checkins WHERE student_id = ? AND created_at = ?",
                (students[name], created_at),
            ):
                run(
                    "INSERT INTO checkins (student_id, message, created_at) "
                    "VALUES (?, ?, ?)",
                    (students[name], "Sample Present", created_at),
                )
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
