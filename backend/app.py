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
from file_tools import (
    get_safe_path,
    list_projects,
    get_project_tree
)


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static"),
    static_url_path="/static"
)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "success": True,
        "message": "Mini Cursor AI is running."
    })


@app.route("/api/projects", methods=["GET"])
def projects():
    try:
        return jsonify({
            "success": True,
            "projects": list_projects()
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 500


@app.route("/api/project-files", methods=["POST"])
def project_files():
    data = request.get_json(silent=True) or {}
    project = data.get("project")

    if not isinstance(project, str) or not project.strip():
        return jsonify({
            "success": False,
            "message": "A project name is required."
        }), 400

    try:
        tree = get_project_tree(project)

        return jsonify({
            "success": True,
            "tree": tree
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "")
    project = data.get("project")

    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({
            "step": "error",
            "content": "Please enter a message.",
            "actions": [],
            "results": []
        }), 400

    project_path = None

    if project is not None:
        if not isinstance(project, str) or not project.strip():
            return jsonify({
                "step": "error",
                "content": "Invalid project selection.",
                "actions": [],
                "results": []
            }), 400

        try:
            safe_project = get_safe_path(project)

            if (
                not safe_project.is_dir()
                or safe_project.is_symlink()
                or safe_project.parent.resolve() != (
                    BASE_DIR / "workspace"
                ).resolve()
            ):
                raise ValueError("Selected project does not exist.")

            project_path = project

        except Exception as error:
            return jsonify({
                "step": "error",
                "content": str(error),
                "actions": [],
                "results": []
            }), 400

    result = run_agent(user_message.strip(), project_path)

    return jsonify(result)


@app.route("/api/preview", methods=["POST"])
def preview():
    data = request.get_json(silent=True) or {}
    project = data.get("project")

    if not isinstance(project, str) or not project.strip():
        return jsonify({
            "success": False,
            "message": "A project name is required."
        }), 400

    try:
        project_root = get_safe_path(project)

        if (
            not project_root.is_dir()
            or project_root.is_symlink()
            or project_root.parent.resolve() != (
                BASE_DIR / "workspace"
            ).resolve()
        ):
            raise ValueError("Project not found.")

        index_file = project_root / "index.html"

        if not index_file.is_file() or index_file.is_symlink():
            return jsonify({
                "success": False,
                "message": "This project does not contain an index.html file."
            }), 404

        preview_url = url_for(
            "preview_file",
            relative_path=f"{project}/index.html"
        )

        return jsonify({
            "success": True,
            "url": preview_url
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "message": str(error)
        }), 400


@app.route("/preview/<path:relative_path>")
def preview_file(relative_path):
    try:
        file_path = get_safe_path(relative_path)

        if not file_path.is_file() or file_path.is_symlink():
            return "File not found.", 404

        return send_file(file_path)

    except Exception:
        return "Invalid preview path.", 400


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )