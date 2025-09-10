from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"mp3", "wav", "ogg", "m4a"}

USERS = {"me": "mypassword", "friend": "herpassword"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload_file():
    username = request.form.get("username")
    password = request.form.get("password")

    if username not in USERS or USERS[username] != password:
        return "Unauthorized", 403

    if "song" not in request.files:
        return "No file part", 400

    file = request.files["song"]
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)
        return redirect(url_for("index"))

    return "Invalid file", 400


@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/songs")
def get_songs():
    """Scan uploads folder and return all songs dynamically."""
    songs = []
    for filename in os.listdir(app.config["UPLOAD_FOLDER"]):
        if allowed_file(filename):
            songs.append({
                "title": filename,
                "uploader": "unknown",  # you can improve by saving uploader info later
                "url": url_for("uploaded_file", filename=filename)
            })
    return jsonify(songs)


if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)
