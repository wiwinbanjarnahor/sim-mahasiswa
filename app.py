import os
import sqlite3
 
from flask import Flask, flash, g, redirect, render_template, request, url_for
 
SCHEMA = """
CREATE TABLE IF NOT EXISTS mahasiswa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nim TEXT UNIQUE NOT NULL,
    nama TEXT NOT NULL,
    prodi TEXT NOT NULL,
    angkatan INTEGER NOT NULL
);
"""
 
 
def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev"),
        DATABASE=os.environ.get("DATABASE", "mahasiswa.db"),
    )
    if test_config:
        app.config.update(test_config)
 
    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db
 
    @app.teardown_appcontext
    def close_db(exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()
 
    with app.app_context():
        get_db().executescript(SCHEMA)
 
    def validasi(form):
        errors = []
        for field in ("nim", "nama", "prodi", "angkatan"):
            if not form.get(field, "").strip():
                errors.append(f"{field.capitalize()} wajib diisi.")
        angkatan = form.get("angkatan", "").strip()
        if angkatan and not angkatan.isdigit():
            errors.append("Angkatan harus berupa angka.")
        return errors
 
    # READ: daftar semua mahasiswa
    @app.route("/")
    def index():
        rows = get_db().execute(
            "SELECT * FROM mahasiswa ORDER BY nim"
        ).fetchall()
        return render_template("index.html", mahasiswa=rows)
 
    # CREATE: tambah mahasiswa
    @app.route("/tambah", methods=["GET", "POST"])
    def tambah():
        if request.method == "POST":
            errors = validasi(request.form)
            if not errors:
                try:
                    db = get_db()
                    db.execute(
                        "INSERT INTO mahasiswa (nim, nama, prodi, angkatan)"
                        " VALUES (?, ?, ?, ?)",
                        (
                            request.form["nim"].strip(),
                            request.form["nama"].strip(),
                            request.form["prodi"].strip(),
                            int(request.form["angkatan"]),
                        ),
                    )
                    db.commit()
                    flash("Data mahasiswa berhasil ditambahkan.")
                    return redirect(url_for("index"))
                except sqlite3.IntegrityError:
                    errors.append("NIM sudah terdaftar.")
            for e in errors:
                flash(e)
        return render_template("form.html", mhs=None)
 
    # UPDATE: ubah data mahasiswa
    @app.route("/edit/<int:id>", methods=["GET", "POST"])
    def edit(id):
        db = get_db()
        mhs = db.execute(
            "SELECT * FROM mahasiswa WHERE id = ?", (id,)
        ).fetchone()
        if mhs is None:
            return "Data tidak ditemukan", 404
        if request.method == "POST":
            errors = validasi(request.form)
            if not errors:
                try:
                    db.execute(
                        "UPDATE mahasiswa SET nim = ?, nama = ?, prodi = ?,"
                        " angkatan = ? WHERE id = ?",
                        (
                            request.form["nim"].strip(),
                            request.form["nama"].strip(),
                            request.form["prodi"].strip(),
                            int(request.form["angkatan"]),
                            id,
                        ),
                    )
                    db.commit()
                    flash("Data mahasiswa berhasil diperbarui.")
                    return redirect(url_for("index"))
                except sqlite3.IntegrityError:
                    errors.append("NIM sudah terdaftar.")
            for e in errors:
                flash(e)
        return render_template("form.html", mhs=mhs)
 
    return app
 
 
app = create_app()
 
if __name__ == "__main__":
    app.run(debug=True)
