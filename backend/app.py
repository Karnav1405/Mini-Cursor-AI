from flask import Flask, jsonify, render_template
from pathlib import Path
from dotenv import load_dotenv
import os

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Initialize Flask
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static")
)

# Home route
@app.route("/")
def home():
    return render_template("index.html")


# Backend connection test
@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Mini Cursor AI backend is running!"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )