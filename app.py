import os, sqlite3, secrets
from datetime import datetime
from pathlib import Path
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, send_from_directory
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash

BASE = Path(__file__).resolve().parent
DB = BASE / "freerecords.db"
UPLOAD_DIR = BASE / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
ALLOWED = {"png", "jpg", "jpeg", "webp", "mp4", "mov"}

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nickname TEXT NOT NULL, player_id TEXT, category TEXT NOT NULL,
            title TEXT NOT NULL, value TEXT NOT NULL, event_date TEXT,
            evidence TEXT NOT NULL, details TEXT, status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL, reviewed_at TEXT
        )""")

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapped

@app.context_processor
def inject():
    return {"admin_logged": bool(session.get("admin"))}

@app.route("/")
def index():
    category = request.args.get("categoria", "Todos")
    with db() as con:
        if category != "Todos":
            records = con.execute("SELECT * FROM records WHERE status='approved' AND category=? ORDER BY reviewed_at DESC", (category,)).fetchall()
        else:
            records = con.execute("SELECT * FROM records WHERE status='approved' ORDER BY reviewed_at DESC").fetchall()
        total = con.execute("SELECT COUNT(*) FROM records WHERE status='approved'").fetchone()[0]
        players = con.execute("SELECT COUNT(DISTINCT nickname) FROM records WHERE status='approved'").fetchone()[0]
    return render_template("index.html", records=records, total=total, players=players, category=category)

@app.route("/recorde/<int:record_id>")
def record_detail(record_id):
    with db() as con:
        record = con.execute("SELECT * FROM records WHERE id=? AND status='approved'", (record_id,)).fetchone()
    if not record: abort(404)
    return render_template("detail.html", record=record)

@app.route("/enviar", methods=["GET", "POST"])
def submit():
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        player_id = request.form.get("player_id", "").strip()
        category = request.form.get("category", "").strip()
        title = request.form.get("title", "").strip()
        value = request.form.get("value", "").strip()
        event_date = request.form.get("event_date", "").strip()
        details = request.form.get("details", "").strip()
        evidence = request.files.get("evidence")
        if not all([nickname, category, title, value]) or not evidence or not evidence.filename:
            flash("Preencha os campos obrigatórios e anexe uma evidência.", "error")
            return render_template("submit.html")
        ext = evidence.filename.rsplit(".", 1)[-1].lower() if "." in evidence.filename else ""
        if ext not in ALLOWED:
            flash("Formato não permitido. Envie PNG, JPG, WEBP, MP4 ou MOV.", "error")
            return render_template("submit.html")
        stored = secrets.token_hex(12) + "." + ext
        evidence.save(UPLOAD_DIR / stored)
        with db() as con:
            con.execute("""INSERT INTO records
                (nickname,player_id,category,title,value,event_date,evidence,details,status,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (nickname, player_id, category, title, value, event_date, stored, details, "pending", datetime.utcnow().isoformat()))
        flash("Envio recebido! Ele ficará pendente até a análise da equipe.", "success")
        return redirect(url_for("submit"))
    return render_template("submit.html")

@app.route("/evidencia/<path:filename>")
def evidence_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = os.environ.get("ADMIN_USER", "admin")
        password_hash = os.environ.get("ADMIN_PASSWORD_HASH")
        password = os.environ.get("ADMIN_PASSWORD")
        entered_user = request.form.get("username", "")
        entered_pass = request.form.get("password", "")
        valid_pass = check_password_hash(password_hash, entered_pass) if password_hash else (password is not None and secrets.compare_digest(password, entered_pass))
        if entered_user == username and valid_pass:
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Usuário ou senha incorretos. Confira as variáveis de ambiente.", "error")
    return render_template("login.html")

@app.route("/admin/sair")
def admin_logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    with db() as con:
        pending = con.execute("SELECT * FROM records WHERE status='pending' ORDER BY created_at DESC").fetchall()
        reviewed = con.execute("SELECT * FROM records WHERE status!='pending' ORDER BY reviewed_at DESC LIMIT 30").fetchall()
    return render_template("admin.html", pending=pending, reviewed=reviewed)

@app.post("/admin/recorde/<int:record_id>/<action>")
@admin_required
def review_record(record_id, action):
    if action not in {"aprovar", "rejeitar"}: abort(404)
    status = "approved" if action == "aprovar" else "rejected"
    with db() as con:
        con.execute("UPDATE records SET status=?, reviewed_at=? WHERE id=? AND status='pending'",
                    (status, datetime.utcnow().isoformat(), record_id))
    flash("Análise registrada.", "success")
    return redirect(url_for("admin_dashboard"))

@app.errorhandler(413)
def too_large(_):
    return "Arquivo muito grande. O limite é 25 MB.", 413

init_db()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
