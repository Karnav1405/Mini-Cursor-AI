# Mini Cursor AI

**A lightweight AI-powered coding assistant that turns natural-language instructions into working project files.**

Mini Cursor AI is a standalone AI coding assistant inspired by tools like Cursor. It allows users to describe an application they want to build, and the AI agent generates or modifies the required project files automatically.

Built using Python, Flask, and the OpenAI API, the application combines LLM-based code generation with custom-built agent tools for file management and project editing.

---

## Overview

The idea behind Mini Cursor AI is simple:

Instead of manually creating files and writing code, users can describe what they want in natural language.

For example:

> "Build a TODO application with a modern dark theme."

The AI processes the request, determines which files need to be created or modified, and returns structured actions. The Python backend executes those actions and updates the project.

Users can then request additional changes:

> "Change the theme to green and make the interface more modern."

The agent uses the existing project context to make relevant modifications rather than starting from scratch.

## Key Features

- **Natural Language to Code:** Describe an application in plain English and let the AI generate the required code.
- **AI Agent Architecture:** Uses an LLM-powered agent with custom Python tools to perform project-related tasks.
- **Automated File Management:** Create, read, write, edit, and list project files.
- **Context-Aware Editing:** Provides existing project files as context to help the AI understand and modify an application.
- **Project Explorer:** Browse available projects and their file structures through the interface.
- **Project Selection:** Switch between projects using the project selector.
- **Live Browser Preview:** Preview generated web applications directly in the browser.
- **Iterative Development:** Give follow-up instructions to improve or modify existing applications.
- **Local Development Environment:** Generated projects are stored locally in the workspace directory.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core backend and agent logic |
| Flask | Backend web framework and API routes |
| OpenAI API | LLM integration and code generation |
| OpenAI Python SDK | Communicating with the language model |
| HTML5 | Frontend structure |
| CSS3 | Interface styling |
| JavaScript | Frontend interactions and API communication |
| python-dotenv | Environment variable management |
| Git & GitHub | Version control and project hosting |

---

## Architecture

Mini Cursor AI follows a simple client-server architecture with an AI agent and a custom tool-execution layer.

```text
              USER
                |
                v
        FRONTEND INTERFACE
         HTML / CSS / JS
                |
                v
          FLASK BACKEND
                |
                v
           AI AGENT
                |
                v
          OPENAI API
                |
                v
       STRUCTURED JSON RESPONSE
                |
                v
       PYTHON ACTION EXECUTOR
                |
        +-------+-------+
        |       |       |
        v       v       v
      Create  Read    Edit
      Files   Files   Files
        |       |       |
        +-------+-------+
                |
                v
        LOCAL WORKSPACE
                |
                v
         BROWSER PREVIEW
```

### How It Works

1. The user enters a natural-language instruction through the frontend.
2. JavaScript sends the request to the Flask backend.
3. The backend passes the instruction and relevant project context to the AI agent.
4. The agent communicates with the OpenAI API using `chat.completions.create()`.
5. The model returns a structured JSON response containing the required actions.
6. Python parses the response and executes the corresponding file-management tools.
7. The frontend refreshes the project explorer and browser preview.

---

## Understanding the AI Implementation

One of the main learning objectives behind this project was understanding how to integrate an LLM into a practical application and how to build a basic AI agent around it.

### 1. OpenAI API Integration

The project uses the OpenAI Python SDK to communicate with a language model.

The main API method used is:

```python
client.chat.completions.create()
```

This method sends messages to the model and receives its response.

The implementation uses:

- **Model:** Configured through environment variables.
- **Messages:** System instructions and user requests.
- **JSON Mode:** Requests structured JSON output.
- **Token Limits:** Controls the maximum response length.
- **Response Parsing:** Python processes the returned JSON.

### 2. AI Agent

The agent is implemented in `backend/agent.py`.

Its main responsibility is to connect the language model with the application's custom tools.

The agent:

- Receives the user's request.
- Reads relevant project context.
- Sends instructions to the language model.
- Receives structured actions.
- Passes those actions to the Python execution layer.

### 3. Custom Agent Tools

The project implements its own file-management tools in Python.

| Tool | Function |
|---|---|
| `create_file` | Creates a new file |
| `write_file` | Writes content into a file |
| `read_file` | Reads an existing file |
| `edit_file` | Modifies existing file content |
| `list_files` | Lists files in a project |

The model decides which actions are required, while Python performs the actual operations.

**Important:** This implementation uses JSON Mode and a custom Python action dispatcher. It does not use native OpenAI function/tool calling.

---

## Project Structure

```text
Mini-Cursor-AI/
│
├── backend/
│   ├── app.py
│   ├── agent.py
│   ├── file_tools.py
│   └── preview.py
│
├── frontend/
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       │
│       └── js/
│           └── app.js
│
├── workspace/
│   ├── stage4-demo/
│   └── todo-app/
│
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

### Backend

- `app.py` – Flask application, API endpoints, project management, and browser preview routes.
- `agent.py` – OpenAI API integration, agent instructions, JSON response handling, and action orchestration.
- `file_tools.py` – File creation, reading, writing, editing, project context, and workspace management.
- `preview.py` – Preview-related functionality.

### Frontend

- `index.html` – Main application interface.
- `style.css` – Application styling and layout.
- `app.js` – Frontend logic, API requests, chat interactions, project selection, and file explorer updates.

### Workspace

The `workspace/` directory stores the applications generated and modified by the AI agent.

---

## Getting Started

Follow these steps to run Mini Cursor AI locally.

### Prerequisites

- Python 3.10 or later
- Git
- An OpenAI API key
- VS Code (recommended)

### 1. Clone the Repository

```bash
git clone https://github.com/Karnav1405/Mini-Cursor-AI.git
```

Navigate into the project:

```bash
cd Mini-Cursor-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory.

Add your configuration:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_supported_model
```

Replace the placeholders with your own API key and a model supported by your API account.

**Security:** Never upload your `.env` file or expose your API key publicly.

### 5. Run the Application

Start the Flask backend:

```bash
python backend/app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

You can now start building applications using natural-language instructions.

---

## Example Usage

**Prompt 1: Create a project**

```text
Build a TODO application with HTML, CSS and JavaScript.
Use a modern dark theme and make the interface responsive.
```

**Prompt 2: Modify an existing project**

```text
Change the application's primary theme to green.
Keep the existing functionality unchanged.
```

**Prompt 3: Improve the interface**

```text
Improve the layout and make the application look more modern.
Do not remove any existing functionality.
```

These examples demonstrate how the agent can generate new files and modify an existing project through follow-up instructions.

---

## Security and Reliability

Some important considerations were included while developing the project:

- **API Key Protection:** Sensitive API credentials are stored in environment variables.
- **Path Validation:** File operations validate paths to prevent access outside the designated workspace.
- **Blocked Files and Directories:** Restricted paths are excluded from file operations and project context.
- **File Size Limits:** Limits help prevent unnecessarily large file reads and context payloads.
- **Structured Responses:** JSON Mode provides a predictable response format for the custom action executor.
- **Error Handling:** The backend handles invalid responses and file-operation errors.

---

## Current Limitations

Mini Cursor AI is an experimental learning project, not a full replacement for professional AI coding environments.

Current limitations include:

- It does not implement a continuous autonomous agent loop.
- It uses one model response per user request, followed by Python execution of the returned actions.
- It does not use native OpenAI function calling.
- It does not currently provide persistent conversation history.
- It does not execute arbitrary terminal commands.
- The browser preview is designed around serving generated project files, rather than providing a complete development runtime.

---

## Development Progress

| Stage | Implementation |
|---|---|
| Stage 1 | Flask application setup |
| Stage 2 | OpenAI API integration |
| Stage 3 | Custom file-management tools |
| Stage 4 | Project execution and browser preview |
| Stage 5 | Intelligent editing of existing projects |
| Stage 6.1 | Project explorer and project selection |

---

## Learning Outcomes

Building this project helped me understand several practical concepts in Generative AI and software development:

- Integrating an LLM into a Python application.
- Understanding the `chat.completions.create()` API.
- Working with system prompts and message roles.
- Using JSON Mode for structured model responses.
- Understanding the fundamentals of AI agents.
- Connecting LLM outputs to custom Python tools.
- Implementing file operations through an action executor.
- Passing existing project context to an LLM.
- Building REST API endpoints using Flask.
- Connecting frontend JavaScript with a Python backend.
- Managing API credentials using environment variables.
- Using Git and GitHub for version control.

---

## Future Improvements

Potential areas for further development:

- Conversation history and context retention.
- Error detection and automatic debugging.
- Improved code editor with file viewing and editing.
- More advanced agent planning and execution.
- Better project previews and development workflows.
- Support for additional programming languages and frameworks.

---

## Author

**Kumar Arnav**

B.Tech – Computer Science and Engineering  
Specialization: Artificial Intelligence and Machine Learning

- GitHub: [@Karnav1405](https://github.com/Karnav1405)
- LinkedIn: [Kumar Arnav](https://www.linkedin.com/in/kumar-arnav-a546ba33)

---

*Mini Cursor AI is a personal learning and development project built to explore practical LLM integration, AI agents, and automated coding workflows.*