
from pathlib import Path
import os

# Project and workspace directories
BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_DIR = BASE_DIR / "workspace"

WORKSPACE_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 200_000
MAX_CONTEXT_FILES = 20
MAX_CONTEXT_CHARS = 40_000

BLOCKED_NAMES = {
    ".env",
    ".env.local",
    ".env.production"
}

BLOCKED_FOLDERS = {
    ".git",
    "venv",
    "node_modules",
    "__pycache__"
}

TEXT_EXTENSIONS = {
    ".html", ".htm", ".css", ".js", ".jsx",
    ".ts", ".tsx", ".json", ".txt", ".md",
    ".py", ".java", ".c", ".cpp", ".h",
    ".xml", ".yaml", ".yml", ".toml",
    ".sql", ".sh"
}


def get_safe_path(relative_path):

    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("A valid file path is required.")

    path = Path(relative_path)

    if path.is_absolute():
        raise ValueError("Absolute paths are not allowed.")

    if any(part in BLOCKED_FOLDERS for part in path.parts):
        raise ValueError("Access to this folder is not allowed.")

    if any(part in BLOCKED_NAMES for part in path.parts):
        raise ValueError("Access to this file is not allowed.")

    full_path = (WORKSPACE_DIR / path).resolve()

    try:
        full_path.relative_to(WORKSPACE_DIR.resolve())
    except ValueError:
        raise ValueError("Access outside workspace is not allowed.")

    return full_path


def create_file(path, content=""):

    if not isinstance(content, str):
        raise ValueError("File content must be text.")

    file_path = get_safe_path(path)

    if file_path.exists():
        raise FileExistsError("File already exists: " + path)

    if len(content.encode("utf-8")) > MAX_FILE_SIZE:
        raise ValueError("File is too large.")

    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")

    return "Created file: " + path


def write_file(path, content):

    if not isinstance(content, str):
        raise ValueError("File content must be text.")

    file_path = get_safe_path(path)

    if len(content.encode("utf-8")) > MAX_FILE_SIZE:
        raise ValueError("File is too large.")

    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")

    return "Written successfully: " + path


def read_file(path):

    file_path = get_safe_path(path)

    if not file_path.is_file():
        raise FileNotFoundError("File not found: " + path)

    if file_path.is_symlink():
        raise ValueError("Symbolic links cannot be read.")

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File is too large to read.")

    content = file_path.read_text(encoding="utf-8")

    return {
        "message": "Read successfully: " + path,
        "output": content
    }


def edit_file(path, find_text, replace_text, replace_all=False):

    if not isinstance(find_text, str) or not find_text:
        raise ValueError("Find text must be a non-empty string.")

    if not isinstance(replace_text, str):
        raise ValueError("Replacement text must be a string.")

    file_path = get_safe_path(path)

    if not file_path.is_file():
        raise FileNotFoundError("File not found: " + path)

    if file_path.is_symlink():
        raise ValueError("Symbolic links cannot be edited.")

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File is too large to edit.")

    content = file_path.read_text(encoding="utf-8")

    if find_text not in content:
        raise ValueError("The requested text was not found.")

    if replace_all:
        updated_content = content.replace(find_text, replace_text)
    else:
        updated_content = content.replace(find_text, replace_text, 1)

    if len(updated_content.encode("utf-8")) > MAX_FILE_SIZE:
        raise ValueError("Updated file is too large.")

    file_path.write_text(updated_content, encoding="utf-8")

    return "Edited successfully: " + path


def list_files(path="."):

    folder_path = get_safe_path(path)

    if not folder_path.is_dir():
        raise NotADirectoryError("Folder not found: " + path)

    if folder_path.is_symlink():
        raise ValueError("Symbolic links cannot be listed.")

    entries = []

    for item in sorted(folder_path.iterdir()):

        if item.is_symlink():
            continue

        if item.name in BLOCKED_FOLDERS or item.name in BLOCKED_NAMES:
            continue

        if item.name.startswith("."):
            continue

        item_type = "Folder" if item.is_dir() else "File"
        entries.append(f"{item_type}: {item.name}")

    output = "\n".join(entries) if entries else "Folder is empty."

    return {
        "message": "Listed folder: " + path,
        "output": output
    }


def get_project_context(project_path):

    """
    Read the active project's text files locally.
    Their contents are supplied to the AI in its existing API request.
    """

    project_dir = get_safe_path(project_path)

    if not project_dir.is_dir():
        raise NotADirectoryError("Project folder not found.")

    if project_dir.is_symlink():
        raise ValueError("Symbolic links cannot be inspected.")

    collected_files = []
    total_chars = 0
    truncated = False

    for current_root, directories, filenames in os.walk(project_dir):

        current_dir = Path(current_root)

        # Do not enter blocked, hidden or symbolic-link directories.
        directories[:] = [
            name for name in directories
            if name not in BLOCKED_FOLDERS
            and name not in BLOCKED_NAMES
            and not name.startswith(".")
            and not (current_dir / name).is_symlink()
        ]

        for filename in sorted(filenames):

            file_path = current_dir / filename

            if file_path.is_symlink():
                continue

            if filename in BLOCKED_NAMES or filename.startswith("."):
                continue

            if file_path.suffix.lower() not in TEXT_EXTENSIONS:
                continue

            if len(collected_files) >= MAX_CONTEXT_FILES:
                truncated = True
                break

            try:
                safe_file = get_safe_path(
                    file_path.relative_to(WORKSPACE_DIR).as_posix()
                )

                if not safe_file.is_file():
                    continue

                if safe_file.stat().st_size > MAX_FILE_SIZE:
                    continue

                content = safe_file.read_text(encoding="utf-8")

                relative_name = safe_file.relative_to(
                    WORKSPACE_DIR
                ).as_posix()

                remaining = MAX_CONTEXT_CHARS - total_chars

                if remaining <= 0:
                    truncated = True
                    break

                if len(content) > remaining:
                    content = content[:remaining]
                    truncated = True

                collected_files.append({
                    "path": relative_name,
                    "content": content
                })

                total_chars += len(content)

                if truncated:
                    break

            except (UnicodeDecodeError, OSError, ValueError):
                continue

        if truncated:
            break

    return {
        "project": project_path,
        "files": collected_files,
        "truncated": truncated
    }


def execute_actions(actions):

    results = []

    if not isinstance(actions, list):
        return results

    # Limit actions per AI response.
    for action in actions[:10]:

        if not isinstance(action, dict):
            results.append({
                "status": "error",
                "message": "Invalid action."
            })
            continue

        function_name = action.get("function")
        inputs = action.get("input", {})

        if not isinstance(inputs, dict):
            results.append({
                "status": "error",
                "message": "Invalid action input."
            })
            continue

        try:

            if function_name == "create_file":

                result = create_file(
                    inputs["path"],
                    inputs.get("content", "")
                )

            elif function_name == "write_file":

                result = write_file(
                    inputs["path"],
                    inputs["content"]
                )

            elif function_name == "read_file":

                result = read_file(inputs["path"])

            elif function_name == "edit_file":

                result = edit_file(
                    inputs["path"],
                    inputs["find_text"],
                    inputs["replace_text"],
                    inputs.get("replace_all", False)
                )

            elif function_name == "list_files":

                result = list_files(
                    inputs.get("path", ".")
                )

            else:
                raise ValueError(
                    "Unknown action: " + str(function_name)
                )

            if isinstance(result, dict):

                results.append({
                    "function": function_name,
                    "status": "success",
                    **result
                })

            else:

                results.append({
                    "function": function_name,
                    "status": "success",
                    "message": result
                })

        except Exception as error:

            results.append({
                "function": function_name,
                "status": "error",
                "message": str(error)
            })

    return results
