from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_DIR = BASE_DIR / "workspace"

WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 200_000
MAX_CONTEXT_FILES = 20
MAX_CONTEXT_CHARS = 40_000

MAX_TREE_FILES = 300
MAX_TREE_DEPTH = 8

BLOCKED_NAMES = {
    ".env",
    ".env.local",
    ".env.production",
}

BLOCKED_FOLDERS = {
    ".git",
    "venv",
    "node_modules",
    "__pycache__",
}

TEXT_EXTENSIONS = {
    ".html", ".css", ".js", ".jsx", ".ts", ".tsx",
    ".json", ".txt", ".md", ".py", ".java", ".c",
    ".cpp", ".h", ".xml", ".yml", ".yaml", ".toml",
    ".sql", ".sh",
}


def get_safe_path(relative_path):
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("A valid relative path is required.")

    requested_path = Path(relative_path)

    if requested_path.is_absolute():
        raise ValueError("Absolute paths are not allowed.")

    if any(part in {"..", "."} for part in requested_path.parts):
        if relative_path not in {".", "./"}:
            raise ValueError("Path traversal is not allowed.")

    if any(part in BLOCKED_FOLDERS for part in requested_path.parts):
        raise ValueError("Access to this folder is not allowed.")

    if any(part in BLOCKED_NAMES for part in requested_path.parts):
        raise ValueError("Access to this file is not allowed.")

    full_path = (WORKSPACE_DIR / requested_path).resolve()

    try:
        full_path.relative_to(WORKSPACE_DIR.resolve())
    except ValueError:
        raise ValueError("Path is outside the workspace.")

    return full_path


def is_blocked_path(path):
    return (
        path.name.startswith(".")
        or path.name in BLOCKED_NAMES
        or path.name in BLOCKED_FOLDERS
    )


def create_file(path, content=""):
    try:
        file_path = get_safe_path(path)

        if file_path.exists():
            return {
                "success": False,
                "message": f"File already exists: {path}"
            }

        if not isinstance(content, str):
            return {
                "success": False,
                "message": "File content must be text."
            }

        if len(content.encode("utf-8")) > MAX_FILE_SIZE:
            return {
                "success": False,
                "message": "File is too large."
            }

        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "message": f"Created {path}"
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


def write_file(path, content):
    try:
        file_path = get_safe_path(path)

        if not isinstance(content, str):
            return {
                "success": False,
                "message": "File content must be text."
            }

        if len(content.encode("utf-8")) > MAX_FILE_SIZE:
            return {
                "success": False,
                "message": "File is too large."
            }

        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "message": f"Updated {path}"
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


def read_file(path):
    try:
        file_path = get_safe_path(path)

        if not file_path.is_file():
            return {
                "success": False,
                "message": f"File not found: {path}"
            }

        if file_path.is_symlink():
            return {
                "success": False,
                "message": "Symbolic links are not allowed."
            }

        if file_path.stat().st_size > MAX_FILE_SIZE:
            return {
                "success": False,
                "message": "File is too large to read."
            }

        content = file_path.read_text(encoding="utf-8")

        return {
            "success": True,
            "message": f"Read {path}",
            "output": content
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


def edit_file(path, find_text, replace_text, replace_all=False):
    try:
        file_path = get_safe_path(path)

        if not file_path.is_file():
            return {
                "success": False,
                "message": f"File not found: {path}"
            }

        if file_path.is_symlink():
            return {
                "success": False,
                "message": "Symbolic links are not allowed."
            }

        content = file_path.read_text(encoding="utf-8")

        if not isinstance(find_text, str) or not find_text:
            return {
                "success": False,
                "message": "A valid find_text is required."
            }

        if not isinstance(replace_text, str):
            return {
                "success": False,
                "message": "replace_text must be text."
            }

        if find_text not in content:
            return {
                "success": False,
                "message": f"Text not found in {path}"
            }

        if replace_all:
            updated_content = content.replace(find_text, replace_text)
        else:
            updated_content = content.replace(find_text, replace_text, 1)

        if len(updated_content.encode("utf-8")) > MAX_FILE_SIZE:
            return {
                "success": False,
                "message": "Updated file is too large."
            }

        file_path.write_text(updated_content, encoding="utf-8")

        return {
            "success": True,
            "message": f"Edited {path}"
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


def list_files(path="."):
    try:
        folder_path = get_safe_path(path)

        if not folder_path.is_dir():
            return {
                "success": False,
                "message": f"Folder not found: {path}"
            }

        items = []

        for item in sorted(folder_path.iterdir(), key=lambda p: p.name.lower()):
            if item.is_symlink() or is_blocked_path(item):
                continue

            item_type = "folder" if item.is_dir() else "file"

            items.append({
                "name": item.name,
                "type": item_type,
                "path": str(item.relative_to(WORKSPACE_DIR)).replace("\\", "/")
            })

        return {
            "success": True,
            "message": f"Listed {path}",
            "output": items
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error)
        }


def list_projects():
    projects = []

    for item in sorted(WORKSPACE_DIR.iterdir(), key=lambda p: p.name.lower()):
        if item.is_symlink() or not item.is_dir() or is_blocked_path(item):
            continue

        index_file = item / "index.html"

        projects.append({
            "name": item.name,
            "path": item.name,
            "has_preview": index_file.is_file() and not index_file.is_symlink()
        })

    return projects


def get_project_tree(project_path):
    project_root = get_safe_path(project_path)

    if not project_root.exists() or not project_root.is_dir():
        raise ValueError("Project not found.")

    if project_root.is_symlink():
        raise ValueError("Symbolic links are not allowed.")

    # Only allow selecting a project directly inside workspace.
    if project_root.parent.resolve() != WORKSPACE_DIR.resolve():
        raise ValueError("Select a project from the workspace root.")

    file_count = 0

    def build_tree(folder, depth=0):
        nonlocal file_count

        if depth > MAX_TREE_DEPTH:
            return []

        children = []

        for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            if item.is_symlink() or is_blocked_path(item):
                continue

            if item.is_file():
                file_count += 1

                if file_count > MAX_TREE_FILES:
                    break

                children.append({
                    "name": item.name,
                    "path": str(item.relative_to(WORKSPACE_DIR)).replace("\\", "/"),
                    "type": "file"
                })

            elif item.is_dir():
                children.append({
                    "name": item.name,
                    "path": str(item.relative_to(WORKSPACE_DIR)).replace("\\", "/"),
                    "type": "folder",
                    "children": build_tree(item, depth + 1)
                })

        return children

    return {
        "name": project_root.name,
        "path": project_root.name,
        "type": "folder",
        "children": build_tree(project_root),
        "truncated": file_count > MAX_TREE_FILES
    }


def get_project_context(project_path):
    try:
        project_root = get_safe_path(project_path)

        if not project_root.exists() or not project_root.is_dir():
            return {
                "project": project_path,
                "files": [],
                "error": "Project not found."
            }

        files = []
        total_chars = 0
        truncated = False

        for root, dirs, filenames in os.walk(project_root):
            dirs[:] = [
                directory for directory in dirs
                if directory not in BLOCKED_FOLDERS
                and not directory.startswith(".")
            ]

            for filename in filenames:
                if filename in BLOCKED_NAMES or filename.startswith("."):
                    continue

                file_path = Path(root) / filename

                if file_path.is_symlink():
                    continue

                if file_path.suffix.lower() not in TEXT_EXTENSIONS:
                    continue

                if len(files) >= MAX_CONTEXT_FILES:
                    truncated = True
                    break

                try:
                    relative_path = file_path.relative_to(WORKSPACE_DIR).as_posix()

                    if file_path.stat().st_size > MAX_FILE_SIZE:
                        continue

                    content = file_path.read_text(encoding="utf-8")
                    remaining_chars = MAX_CONTEXT_CHARS - total_chars

                    if remaining_chars <= 0:
                        truncated = True
                        break

                    if len(content) > remaining_chars:
                        content = content[:remaining_chars]
                        truncated = True

                    files.append({
                        "path": relative_path,
                        "content": content
                    })

                    total_chars += len(content)

                except (OSError, UnicodeDecodeError):
                    continue

            if truncated or len(files) >= MAX_CONTEXT_FILES:
                truncated = True
                break

        return {
            "project": project_path,
            "files": files,
            "truncated": truncated
        }

    except Exception as error:
        return {
            "project": project_path,
            "files": [],
            "error": str(error)
        }


def execute_actions(actions):
    results = []

    if not isinstance(actions, list):
        return results

    for action in actions[:10]:
        if not isinstance(action, dict):
            results.append({
                "success": False,
                "message": "Invalid action."
            })
            continue

        function_name = action.get("function")
        inputs = action.get("input", {})

        if not isinstance(inputs, dict):
            results.append({
                "success": False,
                "message": "Invalid action input."
            })
            continue

        try:
            if function_name == "create_file":
                result = create_file(
                    inputs.get("path"),
                    inputs.get("content", "")
                )

            elif function_name == "write_file":
                result = write_file(
                    inputs.get("path"),
                    inputs.get("content")
                )

            elif function_name == "read_file":
                result = read_file(inputs.get("path"))

            elif function_name == "edit_file":
                result = edit_file(
                    inputs.get("path"),
                    inputs.get("find_text"),
                    inputs.get("replace_text"),
                    inputs.get("replace_all", False)
                )

            elif function_name == "list_files":
                result = list_files(inputs.get("path", "."))

            else:
                result = {
                    "success": False,
                    "message": f"Unknown action: {function_name}"
                }

        except Exception as error:
            result = {
                "success": False,
                "message": str(error)
            }

        results.append({
            "function": function_name,
            "input": inputs,
            **result
        })

    return results