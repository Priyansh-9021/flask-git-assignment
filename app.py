import json
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv()  # reads MONGO_URI from the .env file

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

MONGO_URI = os.getenv("MONGO_URI")
client = None
if MONGO_URI:
    # The connection is only made when the first query runs.
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
collection = client["flask_db"]["submissions"] if client else None


# ---------- Task 1: JSON API route ----------
@app.route("/api")
def api():
    """Read the list from the backend file data.json and return it as JSON."""
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
        return jsonify(data)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        return jsonify({"error": f"Could not read data file: {e}"}), 500


# ---------- Task 2: Form that stores data in MongoDB Atlas ----------
@app.route("/", methods=["GET", "POST"])
def form():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()
        values = {"name": name, "email": email, "message": message}

        # Basic validation
        if not name or not email or not message:
            return render_template(
                "form.html", error="All fields are required.", values=values
            )

        try:
            if collection is None:
                raise RuntimeError("MONGO_URI is not set. Check your .env file.")
            collection.insert_one(values.copy())
        except PyMongoError as e:
            # Database errors: stay on the same page and show the error
            return render_template(
                "form.html", error=f"Database error: {e}", values=values
            )
        except Exception as e:
            return render_template("form.html", error=str(e), values=values)

        # Success: redirect to another page
        return redirect(url_for("success"))

    return render_template("form.html", error=None, values={})


@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)
