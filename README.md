# ⚡ Mini Cursor AI

<h3 align="center">Your AI-powered coding assistant. Built from scratch.</h3>

<p align="center">
  Turn natural-language instructions into code, create projects, and modify existing applications with the power of AI.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Flask-Backend-black?style=for-the-badge&logo=flask&logoColor=white" />
  <img src="https://img.shields.io/badge/OpenAI-API-412991?style=for-the-badge&logo=openai&logoColor=white" />
  <img src="https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black" />
</p>

<p align="center">
  <a href="#-overview">Overview</a> •
  <a href="#-features">Features</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-architecture">Architecture</a> •
  <a href="#-installation">Installation</a>
</p>

---

## ✨ Overview

**Mini Cursor AI** is a standalone AI-powered coding assistant inspired by modern AI development environments like Cursor.

The idea is simple: describe what you want to build, and let the AI handle the code generation and file operations.

Instead of manually creating files and writing code, you can simply tell the assistant:

> "Build a modern TODO application with a dark theme."

The AI interprets your request, generates structured actions, and uses custom Python tools to create the required files.

Need a change?

> "Change the theme to green and improve the interface."

The agent can understand the existing project context and modify the relevant files.

**The goal:** Explore how Large Language Models, custom tools, and agent-based workflows can work together to create a practical AI coding assistant.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 💬 Natural Language Coding | Build applications using plain-English instructions. |
| 🧠 AI Agent | Connects the LLM with custom Python tools. |
| 📁 Automated File Management | Create, read, write, edit, and list project files. |
| 🔄 Intelligent Editing | Modify existing projects using their current context. |
| 🗂️ Project Explorer | Browse project folders and files. |
| 🎯 Project Selection | Switch between different generated projects. |
| 🌐 Browser Preview | Preview generated web applications locally. |
| ⚙️ Iterative Development | Improve applications through follow-up prompts. |

---

## 🖥️ How It Works

The application follows a simple workflow:

```text
       YOUR INSTRUCTION
               |
               v
        FRONTEND (JS)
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
        STRUCTURED JSON
               |
               v
       PYTHON ACTION TOOLS
               |
        +------+------+
        |      |      |
      CREATE  READ   EDIT
        |      |      |
        +------+------+
               |
               v
        LOCAL WORKSPACE
               |
               v
        BROWSER PREVIEW
```

### Example workflow

**01 — Describe**

```text
Build a responsive TODO application
with a modern dark theme.
```

**02 — Generate**

The AI determines which files need to be created and returns structured actions.

**03 — Execute**

Python executes the corresponding file-management operations.

**04 — Preview**

Open the generated application in the browser.

**05 — Improve**

Give additional instructions to modify the existing application.

---

## 🧠 The AI Implementation

This project was built to explore practical LLM integration and the fundamentals of AI agents.

### 01. OpenAI API Integration

The application communicates with a language model using the OpenAI Python SDK.

```python
client.chat.completions.create()
```

The API receives messages containing system instructions, user requests, and relevant project context.

The implementation uses JSON Mode to request structured responses that Python can parse and process.

### 02. Custom AI Agent

The agent is implemented in `backend/agent.py`.

Its responsibilities include:

- Understanding the user's instruction.
- Gathering existing project context.
- Sending the request to the language model.
- Processing the structured JSON response.
- Passing the returned actions to the Python executor.

### 03. Custom Python Tools

Rather than allowing the model to directly access the filesystem, the application uses custom Python functions.

| Tool | Responsibility |
|---|---|
| `create_file` | Create new files |
| `write_file` | Write file content |
| `read_file` | Read existing files |
| `edit_file` | Modify existing files |
| `list_files` | Explore project files |

The LLM decides which actions are needed. Python executes them.

<details>
<summary><b>How the agent processes an instruction</b></summary>

1. Receive the user's request.
2. Collect relevant project context, if a project is selected.
3. Call the OpenAI Chat Completions API.
4. Receive a structured JSON response.
5. Parse and validate the response.
6. Execute the requested actions through Python tools.
7. Return the results to the frontend.

**Implementation detail:** This is a custom tool-execution architecture using JSON Mode and a Python action dispatcher, not native OpenAI function calling or a continuous autonomous agent loop.

</details>

---

## 🏗️ Architecture

```text
Mini-Cursor-AI/
│
├── backend/
│   ├── app.py              # Flask application & API routes
│   ├── agent.py            # LLM integration & agent logic
│   ├── file_tools.py       # Custom file-management tools
│   └── preview.py          # Preview functionality
│
├── frontend/
│   ├── templates/
│   │   └── index.html      # Main interface
│   │
│   └── static/
│       ├── css/
│       │   └── style.css   # Application styling
│       │
│       └── js/
│           └── app.js      # Frontend interactions
│
├── workspace/              # Generated projects
│
├── .env.example            # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,flask,html,css,js,git,github,vscode&perline=8" />
</p>

| Layer | Technologies |
|---|---|
| Backend | Python, Flask |
| AI Integration | OpenAI Python SDK |
| Frontend | HTML, CSS, JavaScript |
| Agent Tools | Custom Python functions |
| Configuration | python-dotenv |
| Version Control | Git, GitHub |

---

## ⚡ Installation

### Prerequisites

- Python 3.10+
- Git
- OpenAI API key

**1. Clone the repository**

```bash
git clone https://github.com/Karnav1405/Mini-Cursor-AI.git
cd Mini-Cursor-AI
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_supported_model
```

Replace the placeholders with your API credentials and a supported model.

**5. Start the application**

```bash
python backend/app.py
```

**6. Open in your browser**

```text
http://127.0.0.1:5000
```

You're ready to build!

---

## 🔐 Security & Reliability

- API credentials are stored in environment variables.
- File paths are validated to restrict operations to the workspace.
- Restricted files and directories are excluded from file operations.
- File-size limits help control context and file processing.
- Structured responses are validated before execution.
- Backend errors are handled during API and file operations.

---

## 📈 Development Roadmap

| Stage | Description | Status |
|---|---|---|
| 01 | Flask application setup | ✅ |
| 02 | OpenAI API integration | ✅ |
| 03 | Custom file-management tools | ✅ |
| 04 | Project execution & browser preview | ✅ |
| 05 | Intelligent editing of existing projects | ✅ |
| 06.1 | Project explorer & project selection | ✅ |
| 06.2 | Conversation history & context | 🔜 |
| 06.3 | Automatic error detection & debugging | 🔜 |
| 06.4 | Advanced IDE interface | 🔜 |

---

## 🎓 What I Learned

Building Mini Cursor AI helped me explore:

- LLM integration using the OpenAI API.
- `chat.completions.create()` and message roles.
- System prompts and structured JSON responses.
- Fundamentals of AI agent architecture.
- Connecting LLM outputs to custom Python tools.
- Context-aware project editing.
- Backend development using Flask.
- Frontend and backend communication.
- Filesystem operations and basic security.
- Git and GitHub workflows.

---

## 🔮 Future Improvements

- Persistent conversation history.
- Automatic debugging and error correction.
- Interactive code editor.
- More advanced agent planning and execution.
- Support for additional programming languages.
- Improved project preview and development experience.

---

## 👨‍💻 Author

<p align="center">
  <b>Kumar Arnav</b><br/>
  Computer Science & Engineering | AI & Machine Learning
  <br/><br/>
  <a href="https://github.com/Karnav1405">
    <img src="https://img.shields.io/badge/GitHub-Karnav1405-181717?style=for-the-badge&logo=github" />
  </a>
  <a href="https://www.linkedin.com/in/kumar-arnav-a546ba33">
    <img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin" />
  </a>
</p>

---

<p align="center">
  <b>Built to learn. Designed to experiment. Powered by AI.</b>
  <br/>
  ⭐ If you find this project interesting, consider giving it a star!
</p>