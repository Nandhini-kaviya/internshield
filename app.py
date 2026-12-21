
import os
import json
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from analyzer import analyze_internship
from extractor import extract_text
from database import (
    init_db, create_post, get_posts,
    get_post, add_comment, get_comments,
    toggle_like
)
from community import generate_feedback

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "internshield-local-secret")

app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx", "png", "jpg", "jpeg"}

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
init_db()


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    file = request.files.get("file")
    url = request.form.get("url", "").strip()
    description = request.form.get("description", "").strip()

    file_path = None

    try:
        if file and file.filename:
            if not allowed_file(file.filename):
                raise ValueError("Only PDF, DOCX, PNG and JPG files are allowed.")

            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(file_path)

        if not file_path and not url and not description:
            raise ValueError("Upload a file, enter a URL or provide internship details.")

        internship_text = extract_text(
            file_path=file_path,
            url=url or None,
            description=description or None
        )

        report = analyze_internship(internship_text)

        return render_template(
            "result.html",
            report=report,
            error=None
        )

    except Exception as error:
        return render_template(
            "result.html",
            report=None,
            error=str(error)
        )

    finally:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass


@app.route("/community")
def community():
    posts = get_posts()
    return render_template("community.html", posts=posts)


@app.route("/create-post", methods=["POST"])
def create_community_post():

    author = request.form.get("author", "").strip()
    title = request.form.get("title", "").strip()
    company = request.form.get("company", "").strip()
    content = request.form.get("content", "").strip()
    category = request.form.get("category", "Internship").strip()

    if not author or not title or not content:
        flash("Please fill in all required fields.")
        return redirect(url_for("community"))

    try:
        feedback = generate_feedback(title, company, content)
        feedback_json = json.dumps(feedback)
    except Exception as error:
        feedback_json = json.dumps({
            "summary": "AI feedback is temporarily unavailable.",
            "strengths": [],
            "suggestions": [],
            "missing_details": [],
            "safety_note": str(error)
        })

    post_id = create_post(
        author, title, company, content,
        category, feedback_json
    )

    return redirect(url_for("view_post", post_id=post_id))


@app.route("/post/<int:post_id>")
def view_post(post_id):

    post = get_post(post_id)

    if not post:
        return "Post not found", 404

    try:
        feedback = json.loads(post["ai_feedback"] or "{}")
    except (json.JSONDecodeError, TypeError):
        feedback = {}

    comments = get_comments(post_id)

    return render_template(
        "post.html",
        post=post,
        feedback=feedback,
        comments=comments
    )


@app.route("/comment/<int:post_id>", methods=["POST"])
def comment(post_id):

    author = request.form.get("author", "").strip()
    content = request.form.get("content", "").strip()

    if author and content and get_post(post_id):
        add_comment(post_id, author, content)

    return redirect(url_for("view_post", post_id=post_id))


@app.route("/like/<int:post_id>", methods=["POST"])
def like(post_id):

    user_name = request.form.get("user_name", "").strip()

    if user_name and get_post(post_id):
        toggle_like(post_id, user_name)

    return redirect(url_for("view_post", post_id=post_id))


@app.errorhandler(413)
def file_too_large(error):
    return "File too large. Maximum upload size is 10 MB.", 413


if __name__ == "__main__":
    app.run(debug=True)
