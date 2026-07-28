import sqlite3
from flask import Flask, request, redirect, g, render_template
from datetime import datetime

app = Flask(__name__)
DB = "/app/data/notes.db"

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute(
            "CREATE TABLE IF NOT EXISTS notes "
            "(id INTEGER PRIMARY KEY, text TEXT, created_at TEXT)"
        )
        columns = [r[1] for r in g.db.execute("PRAGMA table_info(notes)").fetchall()]
        if "created_at" not in columns:
            g.db.execute("ALTER TABLE notes ADD COLUMN created_at TEXT DEFAULT ''")
        g.db.commit()
    return g.db

@app.teardown_appcontext
def close(e):
    if "db" in g:
        g.db.close()

@app.route("/")
def index():
    rows = db().execute("SELECT id, text, created_at FROM notes ORDER BY id DESC").fetchall()
    return render_template("index.html", notes=rows)

@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("text", "").strip()
    if text:
        created_at = datetime.now().strftime("%b %d, %Y  %I:%M %p")
        db().execute("INSERT INTO notes (text, created_at) VALUES (?, ?)", (text, created_at))
        db().commit()
    return redirect("/")

@app.route("/delete/<int:note_id>", methods=["POST"])
def delete(note_id):
    db().execute("DELETE FROM notes WHERE id=?", (note_id,))
    db().commit()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
