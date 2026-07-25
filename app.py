from flask import Flask, request, redirect, render_template
from flask_sqlalchemy import SQLAlchemy
import random
import string

app = Flask(__name__)

# SQLite Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///urls.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Database Model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)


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
    original_url = request.form["url"]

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
        return redirect(url.original_url)

    return "URL Not Found", 404


if __name__ == "__main__":
    app.run(debug=True)