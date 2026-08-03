"""
app.py
Flask entrypoint for the AI Resume Evaluator.
"""

import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from resume_parser import extract_text, UnsupportedFileType
from ai_analyzer import analyze_resume

load_dotenv(".env.local")
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_CONTENT_LENGTH = 8 * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    file = request.files.get("resume")

    if not file or file.filename == "":
        flash("Choose a PDF or DOCX file first.")
        return redirect(url_for("index"))

    if not allowed_file(file.filename):
        flash("Only PDF or DOCX files are supported.")
        return redirect(url_for("index"))

    safe_name = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
    filepath = os.path.join(UPLOAD_DIR, safe_name)
    file.save(filepath)

    try:
        resume_text = extract_text(filepath)
        result = analyze_resume(resume_text)
    except UnsupportedFileType as e:
        flash(str(e))
        return redirect(url_for("index"))
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("index"))
    except RuntimeError as e:
        flash(str(e))
        return redirect(url_for("index"))
    except Exception as e:
        flash(f"Something went wrong while analyzing: {e}")
        return redirect(url_for("index"))
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

    return render_template(
        "index.html",
        result=result,
        original_filename=file.filename,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)