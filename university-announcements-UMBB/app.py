import os
from functools import wraps

import psycopg
from flask import Flask, flash, redirect, render_template, request, session, url_for
from psycopg.rows import dict_row

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://university:university@localhost:5432/university",
)
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")

# Names and study areas are taken from the official Faculty of Sciences pages.
DEPARTMENTS = [
    ("Mathématiques", "Filières publiées : Mathématique et Mathématiques appliquées."),
    ("Physique", "Rattaché au domaine Sciences de la matière."),
    ("Chimie", "Rattaché au domaine Sciences de la matière."),
    ("Informatique", "Filière Informatique et cycle de formation d’ingénieur en Informatique."),
    ("Biologie", "Filières publiées : Sciences biologiques, Biotechnologie, Écologie et Environnement."),
    ("Langues étrangères", "Département répertorié par la Faculté des Sciences."),
]


def get_db():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def initialize_database():
    """Create the tables and add the official Faculty of Sciences departments."""
    with get_db() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS departments (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
             CREATE TABLE IF NOT EXISTS announcements (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        existing = db.execute("SELECT name FROM departments").fetchall()
        existing_names = {department["name"] for department in existing}
        old_samples = {
            "Génie des Procédés Industriels", "Technologie Alimentaire",
            "Génie de l'Environnement", "Génie Mécanique", "Energétique",
            "Maintenance Industrielle", "Génie des Matériaux", "Génie Civil",
        }
        if not existing or old_samples.issubset(existing_names):
            if existing:
                db.execute("DELETE FROM departments")
            with db.cursor() as cur:
                 cur.executemany(
                        "INSERT INTO departments (name, description) VALUES (%s, %s)",
                         DEPARTMENTS,
        )


def initialize_abase():
    """Create the tables and add the official Faculty of Sciences departments."""
    with get_db() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS departments (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS announcements (
                id SERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        existing = db.execute("SELECT name FROM departments").fetchall()
        existing_names = {department["name"] for department in existing}
        old_samples = {
            "Génie des Procédés Industriels", "Technologie Alimentaire",
            "Génie de l'Environnement", "Génie Mécanique", "Energétique",
            "Maintenance Industrielle", "Génie des Matériaux", "Génie Civil",
        }
    if not existing or old_samples.issubset(existing_names):
            if existing:
                db.execute("DELETE FROM departments")
            with db.cursor() as cur:
                cur.executemany(
                    "INSERT INTO departments (name, description) VALUES (%s, %s)",
                    DEPARTMENTS,
                )

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)

    return wrapped


@app.route("/")
def home():
    with get_db() as db:
        announcements = db.execute(
            "SELECT * FROM announcements ORDER BY created_at DESC LIMIT 5"
        ).fetchall()
    return render_template("home.html", announcements=announcements)


@app.route("/departments")
def departments():
    with get_db() as db:
        rows = db.execute("SELECT * FROM departments ORDER BY name").fetchall()
    return render_template("departments.html", departments=rows)


@app.route("/announcements")
def announcements():
    with get_db() as db:
        rows = db.execute("SELECT * FROM announcements ORDER BY created_at DESC").fetchall()
    return render_template("announcements.html", announcements=rows)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin_announcements"))
        flash("Mot de passe incorrect. Réessayez.", "error")
    return render_template("login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/admin")
@admin_required
def admin_announcements():
    with get_db() as db:
        rows = db.execute("SELECT * FROM announcements ORDER BY created_at DESC").fetchall()
    return render_template("admin.html", announcements=rows)


@app.route("/admin/new", methods=["GET", "POST"])
@admin_required
def announcement_new():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "").strip()
        if title and body:
            with get_db() as db:
                db.execute(
                    "INSERT INTO announcements (title, body) VALUES (%s, %s)",
                    (title, body),
                )
            flash("Annonce ajoutée.")
            return redirect(url_for("admin_announcements"))
        flash("Saisissez un titre et un message.")
    return render_template("announcement_form.html", announcement=None)


@app.route("/admin/edit/<int:announcement_id>", methods=["GET", "POST"])
@admin_required
def announcement_edit(announcement_id):
    with get_db() as db:
        announcement = db.execute(
            "SELECT * FROM announcements WHERE id = %s", (announcement_id,)
        ).fetchone()
        if announcement is None:
            return "Announcement not found", 404
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            body = request.form.get("body", "").strip()
            if title and body:
                db.execute(
                    "UPDATE announcements SET title = %s, body = %s WHERE id = %s",
                    (title, body, announcement_id),
                )
                flash("Annonce modifiée.")
                return redirect(url_for("admin_announcements"))
            flash("Saisissez un titre et un message.")
    return render_template("announcement_form.html", announcement=announcement)


@app.route("/admin/delete/<int:announcement_id>", methods=["POST"])
@admin_required
def announcement_delete(announcement_id):
    with get_db() as db:
        db.execute("DELETE FROM announcements WHERE id = %s", (announcement_id,))
    flash("Annonce supprimée.")
    return redirect(url_for("admin_announcements"))


@app.context_processor
def add_helpers():
    return {"format_date": lambda value: value.strftime("%Y-%m-%d") if value else ""}


if __name__ == "__main__":
    # Render runs migrations during startup too; retries allow Postgres to start first.
    import time

    for attempt in range(10):
        try:
            initialize_database()
            break
        except psycopg.OperationalError:
            if attempt == 9:
                raise
            time.sleep(2)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
