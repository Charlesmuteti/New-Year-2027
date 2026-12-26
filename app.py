import os
import sqlite3
import secrets

from pathlib import Path
from urllib.parse import quote

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "newyear.db"

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql://", 1
    )

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static")
)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "development-secret-change-before-deployment"
)

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "change-me")


def get_db():
    if DATABASE_URL:
        import psycopg
        from psycopg.rows import dict_row

        return psycopg.connect(
            DATABASE_URL,
            row_factory=dict_row
        )

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def db_execute(conn, sql, params=()):
    if DATABASE_URL:
        sql = sql.replace("?", "%s")

    return conn.execute(sql, params)


def initialize_database():
    with get_db() as conn:

        if DATABASE_URL:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS greetings (
                    id BIGSERIAL PRIMARY KEY,
                    name VARCHAR(80) NOT NULL,
                    token VARCHAR(100) UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

        else:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS greetings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)


def generate_token():
    while True:
        token = secrets.token_urlsafe(16)

        with get_db() as conn:
            existing = db_execute(
                conn,
                "SELECT id FROM greetings WHERE token = ?",
                (token,)
            ).fetchone()

        if existing is None:
            return token


@app.route("/", methods=["GET", "POST"])
def index():

    if not session.get("admin"):

        if request.method == "POST":

            password = request.form.get("password", "")

            if secrets.compare_digest(password, ADMIN_PASSWORD):
                session["admin"] = True
                return redirect(url_for("index"))

            flash("Incorrect password.")

        return render_template(
            "index.html",
            logged_in=False
        )

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        if not name or len(name) > 80:
            flash("Enter a valid name.")
            return redirect(url_for("index"))

        token = generate_token()

        with get_db() as conn:
            db_execute(
                conn,
                "INSERT INTO greetings (name, token) VALUES (?, ?)",
                (name, token)
            )

        flash("Greeting link successfully generated!")

        return redirect(url_for("index"))

    with get_db() as conn:
        greetings = db_execute(
            conn,
            "SELECT * FROM greetings ORDER BY id DESC"
        ).fetchall()

    return render_template(
        "index.html",
        logged_in=True,
        greetings=greetings
    )


@app.route("/g/<token>")
def greeting(token):

    with get_db() as conn:
        person = db_execute(
            conn,
            "SELECT name FROM greetings WHERE token = ?",
            (token,)
        ).fetchone()

    if person is None:
        return render_template(
            "greeting.html",
            name=None
        ), 404

    return render_template(
        "greeting.html",
        name=person["name"],
        token=token
    )


@app.route("/create-greeting/<token>", methods=["POST"])
def create_greeting(token):

    name = request.form.get("name", "").strip()

    if not name or len(name) > 80:
        flash("Please enter a valid name (1–80 characters).")
        return redirect(url_for("greeting", token=token))

    with get_db() as conn:
        original = db_execute(
            conn,
            "SELECT id FROM greetings WHERE token = ?",
            (token,)
        ).fetchone()

    if original is None:
        return "Invalid greeting link.", 404

    new_token = generate_token()

    with get_db() as conn:
        db_execute(
            conn,
            "INSERT INTO greetings (name, token) VALUES (?, ?)",
            (name, new_token)
        )

    return redirect(url_for("greeting", token=new_token))


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("index"))


@app.context_processor
def utility_functions():

    def greeting_link(token):
        return url_for(
            "greeting",
            token=token,
            _external=True
        )

    def whatsapp_link(name, token):

        link = greeting_link(token)

        message = (
            f"Happy New Year 2027, {name}! "
            f"Here is your special greeting: {link}"
        )

        return "https://wa.me/?text=" + quote(message)

    return dict(
        greeting_link=greeting_link,
        whatsapp_link=whatsapp_link
    )


initialize_database()


if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )