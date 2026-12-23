
from pathlib import Path

from file_tools import get_safe_path


# Only allow common web application files to be previewed.
ALLOWED_EXTENSIONS = {
    ".html",
    ".css",
    ".js",
    ".json",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
    ".map"
}


def get_project_entry(project_path):
    """
    Validate a project folder and locate its index.html.
    All paths must remain inside workspace.
    """

    if not isinstance(project_path, str) or not project_path.strip():
        raise ValueError("Please provide a project folder.")

    project_path = project_path.strip().replace("\\", "/")

    if project_path.startswith("/"):
        raise ValueError("Absolute paths are not allowed.")

    if any(part.startswith(".") for part in Path(project_path).parts if part not in {".", ".."}):
        raise ValueError("Hidden folders cannot be previewed.")

    project_dir = get_safe_path(project_path)

    if not project_dir.is_dir():
        raise NotADirectoryError("Project folder was not found.")

    if project_dir.is_symlink():
        raise ValueError("Symbolic links are not allowed.")

    index_path = get_safe_path(
        "index.html" if project_path == "." else f"{project_path}/index.html"
    )

    if not index_path.is_file():
        raise FileNotFoundError(
            "index.html was not found in the selected project folder."
        )

    if index_path.is_symlink():
        raise ValueError("Symbolic links are not allowed.")

    return project_dir


def get_preview_file(relative_path):
    """
    Validate a requested preview file.
    """

    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("Invalid preview file path.")

    relative_path = relative_path.replace("\\", "/")

    if any(part.startswith(".") for part in Path(relative_path).parts):
        raise ValueError("Hidden files cannot be previewed.")

    file_path = get_safe_path(relative_path)

    if not file_path.is_file():
        raise FileNotFoundError("Preview file was not found.")

    if file_path.is_symlink():
        raise ValueError("Symbolic links are not allowed.")

    if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError("This file type cannot be previewed.")

    return file_path
