
from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_file,
    url_for
)

from pathlib import Path
from dotenv import load_dotenv

from agent import run_agent
from preview import get_project_entry, get_preview_file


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


# AI Agent endpoint
@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "")
    project_path = data.get("project")

    if not isinstance(user_message, str):
        return jsonify({
            "step": "error",
            "content": "Invalid message."
        }), 400

    user_message = user_message.strip()

    if not user_message:
        return jsonify({
            "step": "error",
            "content": "Please enter a message."
        }), 400

    if project_path is not None and not isinstance(project_path, str):
        return jsonify({
            "step": "error",
            "content": "Invalid project path."
        }), 400

    # Send the instruction and active project to the AI Agent.
    result = run_agent(user_message, project_path)

    return jsonify(result)


# Preview project API
@app.route("/api/preview", methods=["POST"])
def preview_project():

    data = request.get_json(silent=True) or {}

    project_path = data.get("project", "")

    if not isinstance(project_path, str):
        return jsonify({
            "status": "error",
            "message": "Invalid project path."
        }), 400

    try:

        get_project_entry(project_path)

        if project_path.strip().replace("\\", "/") == ".":
            relative_path = "index.html"
        else:
            relative_path = (
                project_path.strip().replace("\\", "/")
                + "/index.html"
            )

        preview_url = url_for(
            "preview_file",
            relative_path=relative_path
        )

        return jsonify({
            "status": "success",
            "message": "Project is ready for preview.",
            "project": project_path,
            "preview_url": preview_url
        })

    except Exception as error:

        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# Serve generated project files
@app.route("/preview/<path:relative_path>")
def preview_file(relative_path):

    try:

        file_path = get_preview_file(relative_path)

        return send_file(
            file_path,
            conditional=True
        )

    except Exception:

        return jsonify({
            "status": "error",
            "message": "Preview file not found or access denied."
        }), 404


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
