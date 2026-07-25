from flask import Flask, request, redirect, render_template, jsonify
from flask_sqlalchemy import SQLAlchemy
import random
import string
from datetime import datetime

app = Flask(__name__)

# SQLite Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///urls.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Database Model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    original_url = db.Column(
        db.String(500),
        nullable=False
    )

    short_code = db.Column(
        db.String(10),
        unique=True,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    clicks = db.Column(
        db.Integer,
        default=0
    )


# Create Database
with app.app_context():
    db.create_all()


# Generate Random Short Code
def generate_code(length=6):
    characters = string.ascii_letters + string.digits

    while True:
        code = "".join(random.choices(characters, k=length))
        if not URL.query.filter_by(short_code=code).first():
            return code


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Shorten URL
@app.route("/shorten", methods=["POST"])
def shorten():
    original_url = request.form["url"].strip()

    # Add https:// if user doesn't provide it
    if not original_url.startswith(("http://", "https://")):
        original_url = "https://" + original_url

    # Check if URL already exists
    existing_url = URL.query.filter_by(original_url=original_url).first()

    if existing_url:
        return f"http://127.0.0.1:5000/{existing_url.short_code}"

    # Generate a new short code
    code = generate_code()

    new_url = URL(
        original_url=original_url,
        short_code=code
    )

    db.session.add(new_url)
    db.session.commit()

    return f"http://127.0.0.1:5000/{code}"


# Redirect
@app.route("/<short_code>")
def redirect_url(short_code):
    url = URL.query.filter_by(short_code=short_code).first()

    if url:
        # Increase click count
        url.clicks += 1
        db.session.commit()

        return redirect(url.original_url)

    return "URL Not Found", 404

# Get All Stored URLs
@app.route("/api/urls", methods=["GET"])
def get_all_urls():

    urls = URL.query.all()

    data = []

    for url in urls:
        data.append({
            "id": url.id,
            "original_url": url.original_url,
            "short_code": url.short_code,
            "short_url": f"http://127.0.0.1:5000/{url.short_code}",
            "clicks": url.clicks,
            "created_at": url.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify(data)

if __name__ == "__main__":
    app.run(debug=True)