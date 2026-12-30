import os
import json
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "ganti-dengan-kunci-rahasia-kamu-123"
ADMIN_PASSWORD = "cinta"  # Ganti password halaman admin di sini

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
DB_PATH = os.path.join(BASE_DIR, "responses.db")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

QUESTIONS = [
    # Part 1 — About You
    {"part": "Part 1 — About You 🌷", "text": "Apa hal sederhana yang akhir-akhir ini berhasil bikin kamu bahagia?"},
    {"part": "Part 1 — About You 🌷", "text": "Ada nggak sesuatu yang sebenarnya ingin kamu ceritakan, tapi belum menemukan waktu yang tepat?"},
    {"part": "Part 1 — About You 🌷", "text": "Apa hal tentang dirimu yang menurutmu jarang diketahui orang lain?"},
    {"part": "Part 1 — About You 🌷", "text": "Kalau bisa mengulang satu momen dalam hidupmu, momen apa yang ingin kamu ulangi?"},
    {"part": "Part 1 — About You 🌷", "text": "Apa ketakutan yang paling sering kamu pikirkan tentang masa depan?"},
    # Part 2 — About Us
    {"part": "Part 2 — About Us 🧸", "text": "Kapan pertama kali kamu merasa nyaman sama aku?"},
    {"part": "Part 2 — About Us 🧸", "text": "Apa momen kita yang paling ingin kamu simpan selamanya?"},
    {"part": "Part 2 — About Us 🧸", "text": "Hal kecil apa yang aku lakukan dan ternyata sangat berarti buat kamu?"},
    {"part": "Part 2 — About Us 🧸", "text": "Pernah nggak ada sikapku yang membuatmu sedih tetapi kamu memilih diam?"},
    {"part": "Part 2 — About Us 🧸", "text": "Menurutmu, apa yang masih perlu kita perbaiki dalam hubungan ini?"},
    # Part 3 — From The Heart
    {"part": "Part 3 — From The Heart 💗", "text": "Apa arti dicintai dengan benar menurut kamu?"},
    {"part": "Part 3 — From The Heart 💗", "text": "Ketika kamu sedang tidak baik-baik saja, bagaimana cara terbaik aku menemanimu?"},
    {"part": "Part 3 — From The Heart 💗", "text": "Apa hal yang paling kamu takutkan jika kita menghadapi masa sulit bersama?"},
    {"part": "Part 3 — From The Heart 💗", "text": "Apa impian yang ingin kamu wujudkan bersamaku?"},
    {"part": "Part 3 — From The Heart 💗", "text": "Kalau suatu hari nanti kita membaca kembali semua jawaban ini, apa pesan yang ingin kamu sampaikan untuk diri kita saat ini?"},
]

PHOTO_CATEGORIES = [
    {"key": "photo_best", "label": "Your Best Picture ✨", "desc": "Foto terbaik menurut kamu."},
    {"key": "photo_funny", "label": "Your Funniest Picture 😹", "desc": "Foto terlucu yang kamu punya."},
    {"key": "photo_us", "label": "Our Favorite Memory 💑", "desc": "Foto kita yang paling kamu suka."},
    {"key": "photo_memorable", "label": "Most Memorable 📸", "desc": "Foto yang paling berkesan."},
    {"key": "photo_random", "label": "Random Picture 🦖", "desc": "Foto random yang pengen kamu tunjukin."},
]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            answers TEXT,
            photos TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def index():
    return render_template("index.html", questions=QUESTIONS, photo_categories=PHOTO_CATEGORIES)

@app.route("/submit", methods=["POST"])
def submit():
    answers = []
    for i, q in enumerate(QUESTIONS):
        ans = request.form.get(f"q_{i}", "").strip()
        answers.append({"question": q["text"], "part": q["part"], "answer": ans})

    saved_photos = {}
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    for cat in PHOTO_CATEGORIES:
        file = request.files.get(cat["key"])
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(f"{timestamp}_{cat['key']}_{file.filename}")
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            saved_photos[cat["label"]] = filename

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO submissions (created_at, answers, photos) VALUES (?, ?, ?)",
        (datetime.now().strftime("%d %b %Y, %H:%M"), json.dumps(answers, ensure_ascii=False), json.dumps(saved_photos)),
    )
    conn.commit()
    conn.close()

    return {"status": "ok"}

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["is_admin"] = True
        else:
            return render_template("admin.html", error="Password salah 🥺", logged_in=False)

    if not session.get("is_admin"):
        return render_template("admin.html", logged_in=False)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, created_at, answers, photos FROM submissions ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()

    submissions = []
    for r in rows:
        submissions.append({
            "id": r[0],
            "created_at": r[1],
            "answers": json.loads(r[2]),
            "photos": json.loads(r[3]),
        })
    return render_template("admin.html", logged_in=True, submissions=submissions)

@app.route("/logout")
def logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(debug=True)
