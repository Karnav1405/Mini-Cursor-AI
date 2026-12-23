
import os
import json

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from file_tools import execute_actions, get_project_context


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")


SYSTEM_PROMPT = """
You are Mini Cursor AI, an intelligent coding assistant.

Your job is to create and modify software projects.

AVAILABLE ACTIONS:

1. create_file
   Input: path, content (optional)

2. write_file
   Input: path, content

3. read_file
   Input: path

4. edit_file
   Input: path, find_text, replace_text, replace_all (optional)

5. list_files
   Input: path (optional)

IMPORTANT RULES:

PROJECT EDITING:

- You may receive an ACTIVE PROJECT CONTEXT containing existing files.
- Read and understand that context before making changes.
- When the user asks to modify the active project, modify that project.
- Do not create a new project folder for a normal modification request.
- Only change files relevant to the user's request.
- Preserve existing functionality and unrelated code.
- Do not replace an entire file unless necessary.
- Prefer edit_file for small, precise changes.
- Use write_file when a complete file rewrite is genuinely needed.
- Use the existing file paths provided in the project context.
- If a required file is missing, create it in the active project.
- If the context is incomplete, use read_file or list_files when useful.
- Never pretend you inspected a file that was not provided or read.

NEW PROJECTS:

- When the user asks to build a new application, create its actual files.
- Use a separate, descriptive project folder.
- Prefer HTML, CSS and JavaScript for simple web apps.
- Generate complete working code, not placeholders.
- For a To-Do app, use a folder named todo-app
  and create index.html, styles.css and script.js.

GENERAL RULES:

- All paths must be relative to the workspace folder.
- Never access secrets or files outside workspace.
- Do not ask the Python backend to execute arbitrary terminal commands.
- Never claim a file operation succeeded before receiving its result.
- For normal questions, do not create unnecessary files.
- Keep responses concise.
- Keep generated code concise but fully functional.
- Avoid unnecessary comments and excessive decorative CSS.
- Ensure all requested files are included.
- Do not sacrifice functionality to save tokens.
- Return no more than 10 file actions.

Return ONLY valid JSON.

For a project task, use this structure:

{
    "step": "plan",
    "content": "Brief explanation of the changes.",
    "actions": [
        {
            "function": "edit_file",
            "input": {
                "path": "todo-app/styles.css",
                "find_text": "old CSS",
                "replace_text": "new CSS"
            }
        }
    ]
}

For normal questions, use:

{
    "step": "output",
    "content": "Your answer here",
    "actions": []
}
"""


def run_agent(user_message, project_path=None):

    try:

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Inspect the active project locally.
        # This does not make an additional AI API request.
        if project_path:

            project_context = get_project_context(project_path)

            context_text = json.dumps(
                project_context,
                ensure_ascii=False
            )

            messages.append({
                "role": "user",
                "content": (
                    "ACTIVE PROJECT CONTEXT:\n"
                    "The following JSON contains the current project "
                    "files. Use it when the user requests modifications. "
                    "Do not change unrelated files.\n\n"
                    + context_text
                )
            })

        messages.append({
            "role": "user",
            "content": user_message
        })

        response = client.chat.completions.create(

            model=MODEL,

            messages=messages,

            response_format={
                "type": "json_object"
            },

            reasoning_effort="none",

            max_completion_tokens=9000
        )

        choice = response.choices[0]

        print("\n--- FINISH REASON ---")
        print(choice.finish_reason)

        print("\n--- TOKEN USAGE ---")
        print(response.usage)

        if choice.finish_reason == "length":

            return {
                "step": "error",
                "content": (
                    "The AI response reached its token limit "
                    "and was incomplete. No file actions were executed. "
                    "Please simplify the request or split it "
                    "into smaller tasks."
                ),
                "actions": [],
                "results": []
            }

        ai_response = choice.message.content

        if not ai_response:
            raise ValueError("The AI returned an empty response.")

        print("\n--- RAW AI RESPONSE ---")
        print(repr(ai_response[-1500:]))

        parsed_response = json.loads(ai_response)

        if not isinstance(parsed_response, dict):
            raise ValueError("The AI returned an invalid JSON structure.")

        actions = parsed_response.get("actions", [])

        if not isinstance(actions, list):
            raise ValueError("The AI returned an invalid actions list.")

        # Execute the actions using the local Python tools.
        results = execute_actions(actions)

        parsed_response["results"] = results
        parsed_response["actions"] = actions

        # Preserve the active project path for the frontend.
        if project_path:
            parsed_response["project"] = project_path

        # Record token usage for cost monitoring.
        usage = response.usage

        if usage:

            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens

            estimated_cost = (
                input_tokens * 0.10 +
                output_tokens * 0.50
            ) / 1_000_000

            parsed_response["usage"] = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": usage.total_tokens,
                "estimated_cost_usd": round(estimated_cost, 8)
            }

            print("\n--- API USAGE ---")
            print("Model:", MODEL)
            print("Input tokens:", input_tokens)
            print("Output tokens:", output_tokens)
            print("Estimated cost: $", estimated_cost)

        return parsed_response

    except Exception as error:

        print("\n--- AGENT ERROR ---")
        print(error)

        return {
            "step": "error",
            "content": str(error),
            "actions": [],
            "results": []
        }
