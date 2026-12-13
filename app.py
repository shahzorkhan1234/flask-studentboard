"""
Guestbook backend.
This is the "server" — it runs Python, talks to the database,
and sends HTML back to the browser.

WHERE is the data stored? That's decided by config.py (the feature
switch). The SQL below is the SAME either way — only the storage
location changes. That's the whole lesson of this commit: your data can
move to the cloud without your SQL changing.
"""
from flask import Flask, render_template, request, redirect
from pathlib import Path
import sqlite3

import config

app = Flask(__name__)

# Local file path (used only when the switch is OFF / no Turso secrets).
LOCAL_DB = Path(__file__).resolve().parent / config.LOCAL_DB_FILE

# When using Turso, we make one client and reuse it.
_turso = None
if config.USE_TURSO:
    import libsql_client
    _turso = libsql_client.create_client_sync(
        url=config.TURSO_DATABASE_URL,
        auth_token=config.TURSO_AUTH_TOKEN,
    )


def run(sql, params=()):
    """Run one SQL command against whichever database the switch picked.

    Returns a list of rows. Each row can be read by column name, e.g.
    row["name"], so the rest of the code looks the same for both
    databases.
    """
    if config.USE_TURSO:
        result = _turso.execute(sql, list(params))
        # Turn Turso rows into dictionaries so row["name"] works.
        return [dict(zip(result.columns, row)) for row in result.rows]
    else:
        conn = sqlite3.connect(LOCAL_DB)
        conn.row_factory = sqlite3.Row  # lets us use column names
        cur = conn.execute(sql, params)
        rows = [dict(r) for r in cur.fetchall()]
        conn.commit()
        conn.close()
        return rows


def setup():
    # Make the table the first time. A table is like a spreadsheet:
    # each row is one signature, with an id, a name, and a message.
    run("""
        CREATE TABLE IF NOT EXISTS signatures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            message TEXT
        )
    """)


setup()


@app.route("/")
def home():
    # Read every signature, newest first, and hand them to the page.
    rows = run("SELECT name, message FROM signatures ORDER BY id DESC")
    return render_template("index.html", signatures=rows)


@app.route("/sign", methods=["POST"])
def sign():
    # This runs when someone submits the form.
    name = request.form.get("name", "").strip()
    message = request.form.get("message", "").strip()
    if name:  # only save if they typed a name
        run(
            "INSERT INTO signatures (name, message) VALUES (?, ?)",
            (name, message),
        )
    return redirect("/")  # reload the page to show the new signature


if __name__ == "__main__":
    app.run(debug=True)
