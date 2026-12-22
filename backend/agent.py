import os
import json
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env before initializing OpenAI
load_dotenv(BASE_DIR / ".env")

# Initialize OpenAI client
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1")


SYSTEM_PROMPT = """
You are Mini Cursor AI, an intelligent coding assistant.

Your job is to help users create and modify software projects.

Follow this workflow:

1. Understand the user's instruction.
2. Create a clear plan.
3. Identify the files and technologies required.
4. Explain the actions that should be performed.
5. Provide a useful response.

IMPORTANT RULES:

- Be practical and precise.
- Prefer HTML, CSS and JavaScript for simple web applications.
- Do not claim that you created or modified files.
- Do not claim that you executed code.
- At this stage, you can only plan and explain actions.
- Never invent execution results.

Return ONLY valid JSON using this structure:

{
    "step": "plan",
    "content": "Explain the plan here",
    "actions": [
        {
            "function": "create_file",
            "input": {
                "path": "index.html"
            }
        }
    ]
}

For a normal question or completed explanation, use:

{
    "step": "output",
    "content": "Your response here",
    "actions": []
}

The available action names are currently planning examples.
Do not claim that any action has been executed.
"""

def run_agent(user_message):

    try:

        response = client.chat.completions.create(
            model=MODEL,
            response_format={
                "type":"json_object"
            },

            messages=[{"role": "system","content": SYSTEM_PROMPT},
                    {"role": "user","content": user_message}
            ]
        )

        ai_response = response.choices[0].message.content

        parsed_response = json.loads(ai_response)

        return parsed_response

    except Exception as error:

        return{
            "step": "error",
            "content": str(error),
            "actions": []
        }
        