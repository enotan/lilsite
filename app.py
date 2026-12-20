from pathlib import Path
import sqlite3

from flask import Flask, abort, jsonify, request, send_from_directory

app = Flask(__name__, static_folder="public", static_url_path="")


def database():
    db = sqlite3.connect("guestbook.db")
    db.row_factory = sqlite3.Row
    return db


with database() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)


@app.get("/")
def index():
    return app.send_static_file("index.html")


RICES_DIR = Path(app.static_folder) / "assets" / "rices"
ART_DIR = Path(app.static_folder) / "assets" / "art"

IMAGE_SIGNATURES = {
    b"\x89PNG": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
    b"GIF8": "image/gif",
}


def image_type(path):
    with open(path, "rb") as f:
        head = f.read(12)
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    for signature, mimetype in IMAGE_SIGNATURES.items():
        if head.startswith(signature):
            return mimetype
    return None


@app.get("/api/rices")
def list_rices():
    files = sorted(p.name for p in RICES_DIR.iterdir() if p.is_file() and image_type(p))
    return jsonify(files)


@app.get("/rices/<path:name>")
def rice_image(name):
    path = RICES_DIR / name
    if not path.is_file() or path.parent != RICES_DIR:
        abort(404)
    mimetype = image_type(path)
    if not mimetype:
        abort(404)
    return send_from_directory(RICES_DIR, name, mimetype=mimetype)


@app.get("/api/art")
def list_art():
    files = sorted(p.name for p in ART_DIR.iterdir() if p.is_file() and image_type(p))
    return jsonify(files)


@app.get("/art/<path:name>")
def art_image(name):
    path = ART_DIR / name
    if not path.is_file() or path.parent != ART_DIR:
        abort(404)
    mimetype = image_type(path)
    if not mimetype:
        abort(404)
    return send_from_directory(ART_DIR, name, mimetype=mimetype)


@app.get("/api/messages")
def get_messages():
    with database() as db:
        messages = db.execute("""
            SELECT * FROM messages
            ORDER BY id DESC
        """).fetchall()

    return jsonify([dict(message) for message in messages])


@app.post("/api/messages")
def send_message():
    data = request.get_json()

    if data["type"] not in ["text", "drawing"]:
        return {"error": "Invalid type"}, 400

    with database() as db:
        db.execute(
            """
            INSERT INTO messages (type, content)
            VALUES (?, ?)
        """,
            (data["type"], data["content"]),
        )

    return {"success": True}, 201


if __name__ == "__main__":
    app.run()
