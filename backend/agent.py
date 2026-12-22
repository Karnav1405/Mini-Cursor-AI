
import os
import json

from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

from file_tools import execute_actions


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")


SYSTEM_PROMPT = """
You are Mini Cursor AI, an intelligent coding assistant.

Your job is to create and modify software projects.

You can use these actions:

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

- All paths must be relative to the workspace folder.
- Never access secrets or files outside workspace.
- Prefer HTML, CSS and JavaScript for simple web apps.
- When asked to build an application, create its actual files.
- Generate complete working code, not placeholders.
- Use one AI response to plan and provide all necessary file actions.
- Do not ask the Python backend to execute arbitrary terminal commands.
- Never claim a file operation succeeded before receiving its result.
- For normal questions, do not create unnecessary files.
- Keep responses concise.
- Keep generated code concise but fully functional.
- Avoid unnecessary comments and excessive decorative CSS.
- Ensure all requested files are included in the response.
- Do not sacrifice functionality to save tokens.

For a To-Do app, use a folder named todo-app
and create index.html, styles.css and script.js.

Return ONLY valid JSON in this format:

{
    "step": "plan",
    "content": "Briefly explain what you are creating.",
    "actions": [
        {
            "function": "write_file",
            "input": {
                "path": "todo-app/index.html",
                "content": "HTML CODE HERE"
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


def run_agent(user_message):

    try:

        response = client.chat.completions.create(

            model=MODEL,

            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],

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

        # Check whether the AI response was cut off.
        if choice.finish_reason == "length":

            return {
                "step": "error",
                "content": (
                    "The AI response reached its token limit "
                    "and was incomplete. No files were created. "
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

        # Convert the AI JSON response into a Python dictionary.
        parsed_response = json.loads(ai_response)

        actions = parsed_response.get("actions", [])

        # Python executes the actions.
        # No additional API request is needed.
        results = execute_actions(actions)

        parsed_response["results"] = results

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
