const userInput = document.getElementById("user-input");
const sendButton = document.getElementById("send-button");
const chatMessages = document.getElementById("chat-messages");
const statusElement = document.getElementById("status");

const previewPanel = document.getElementById("preview-panel");
const previewFrame = document.getElementById("preview-frame");
const previewProjectName = document.getElementById("preview-project-name");
const refreshPreviewButton = document.getElementById("refresh-preview");

const projectSelect = document.getElementById("project-select");
const selectedProjectLabel = document.getElementById("selected-project-label");
const fileTree = document.getElementById("file-tree");

const refreshProjectsButton = document.getElementById("refresh-projects");
const refreshFilesButton = document.getElementById("refresh-files");

let currentProject = null;
let currentPreviewUrl = null;
let availableProjects = [];


/* ----------------------------------
   CHAT MESSAGES
---------------------------------- */

function addMessage(message, type = "assistant") {
    const messageElement = document.createElement("div");
    messageElement.className = `message ${type}-message`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = type === "user" ? "You" : "AI";

    const content = document.createElement("div");
    content.className = "message-content";

    const sender = document.createElement("div");
    sender.className = "message-sender";
    sender.textContent = type === "user" ? "You" : "Mini Cursor AI";

    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    content.appendChild(sender);
    content.appendChild(paragraph);

    messageElement.appendChild(avatar);
    messageElement.appendChild(content);

    chatMessages.appendChild(messageElement);

    chatMessages.scrollTop = chatMessages.scrollHeight;

    return content;
}


function addLog(content, message) {
    const paragraph = document.createElement("p");
    paragraph.textContent = message;

    content.appendChild(paragraph);
}


/* ----------------------------------
   PATH HELPERS
---------------------------------- */

function normalizePath(path) {
    if (!path || typeof path !== "string") {
        return null;
    }

    return path
        .replaceAll("\\", "/")
        .replace(/^\/+|\/+$/g, "");
}


function getProjectFromActions(actions) {
    if (!Array.isArray(actions)) {
        return null;
    }

    const paths = [];

    for (const action of actions) {
        const path = normalizePath(action?.input?.path);

        if (!path) {
            continue;
        }

        paths.push(path);
    }

    // Prefer paths that contain index.html.
    const indexPath = paths.find(path =>
        path.toLowerCase().endsWith("/index.html")
    );

    if (indexPath) {
        return indexPath.split("/")[0];
    }

    // Otherwise use the first meaningful project folder.
    const filePath = paths.find(path => path.includes("/"));

    if (filePath) {
        return filePath.split("/")[0];
    }

    return null;
}


function hasSuccessfulChanges(actions, results) {
    if (!Array.isArray(actions) || !Array.isArray(results)) {
        return false;
    }

    const modifyingFunctions = [
        "create_file",
        "write_file",
        "edit_file"
    ];

    return results.some((result, index) => {
        const action = actions[index];

        return (
            result?.success === true &&
            modifyingFunctions.includes(action?.function)
        );
    });
}


/* ----------------------------------
   PROJECT LIST
---------------------------------- */

async function loadProjects(preferredProject = null) {
    try {
        const response = await fetch("/api/projects");
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Unable to load projects.");
        }

        availableProjects = Array.isArray(data.projects)
            ? data.projects
            : [];

        projectSelect.innerHTML = "";

        const emptyOption = document.createElement("option");
        emptyOption.value = "";
        emptyOption.textContent = "No project selected";

        projectSelect.appendChild(emptyOption);

        for (const project of availableProjects) {
            const option = document.createElement("option");

            option.value = project.path;
            option.textContent = project.name;

            projectSelect.appendChild(option);
        }

        const requestedProject = preferredProject || currentProject;

        if (
            requestedProject &&
            availableProjects.some(project => project.path === requestedProject)
        ) {
            projectSelect.value = requestedProject;
            await selectProject(requestedProject, false);
        } else {
            currentProject = null;
            sessionStorage.removeItem("miniCursorProject");

            projectSelect.value = "";
            selectedProjectLabel.textContent = "No active project";

            fileTree.innerHTML = `
                <div class="explorer-empty">
                    Select a project to view its files.
                </div>
            `;
        }

    } catch (error) {
        console.error("Project loading error:", error);

        fileTree.textContent = "Unable to load projects.";
        statusElement.textContent = error.message;
    }
}


/* ----------------------------------
   PROJECT SELECTION
---------------------------------- */

async function selectProject(projectPath, updateSelector = true) {
    if (!projectPath) {
        currentProject = null;
        currentPreviewUrl = null;

        sessionStorage.removeItem("miniCursorProject");

        selectedProjectLabel.textContent = "No active project";
        fileTree.innerHTML = `
            <div class="explorer-empty">
                Select a project to view its files.
            </div>
        `;

        previewPanel.hidden = true;
        previewFrame.src = "about:blank";

        return;
    }

    currentProject = projectPath;

    sessionStorage.setItem("miniCursorProject", projectPath);

    if (updateSelector) {
        projectSelect.value = projectPath;
    }

    selectedProjectLabel.textContent = projectPath;

    await loadProjectFiles();

    await previewProject(projectPath);
}


async function loadProjectFiles() {
    if (!currentProject) {
        return;
    }

    fileTree.innerHTML = `
        <div class="explorer-empty">
            Loading project files...
        </div>
    `;

    try {
        const response = await fetch("/api/project-files", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                project: currentProject
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || "Unable to load project files.");
        }

        fileTree.innerHTML = "";

        renderTree(data.tree, fileTree);

        if (data.tree.truncated) {
            const notice = document.createElement("div");
            notice.className = "explorer-empty";
            notice.textContent = "File list limited to the first 300 files.";
            fileTree.appendChild(notice);
        }

    } catch (error) {
        console.error("File explorer error:", error);

        fileTree.innerHTML = "";

        const errorMessage = document.createElement("div");
        errorMessage.className = "explorer-empty";
        errorMessage.textContent = error.message;

        fileTree.appendChild(errorMessage);
    }
}


/* ----------------------------------
   FILE TREE RENDERING
---------------------------------- */

function renderTree(node, container) {
    if (!node || !Array.isArray(node.children)) {
        return;
    }

    for (const child of node.children) {
        const item = document.createElement("div");
        item.className = "tree-item";

        const row = document.createElement("div");
        row.className = "tree-row";

        const icon = document.createElement("span");
        icon.className = "tree-icon";

        const name = document.createElement("span");
        name.className = "tree-name";
        name.textContent = child.name;

        row.appendChild(icon);
        row.appendChild(name);

        if (child.type === "folder") {
            icon.textContent = "▸";

            const childrenContainer = document.createElement("div");
            childrenContainer.className = "tree-children";
            childrenContainer.hidden = true;

            row.style.cursor = "pointer";

            row.addEventListener("click", () => {
                childrenContainer.hidden = !childrenContainer.hidden;
                icon.textContent = childrenContainer.hidden ? "▸" : "▾";
            });

            item.appendChild(row);
            item.appendChild(childrenContainer);

            renderTree(child, childrenContainer);

        } else {
            icon.textContent = "•";
            row.title = child.path;
            item.appendChild(row);
        }

        container.appendChild(item);
    }
}


/* ----------------------------------
   BROWSER PREVIEW
---------------------------------- */

async function previewProject(projectPath) {
    if (!projectPath) {
        return;
    }

    try {
        const response = await fetch("/api/preview", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                project: projectPath
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            previewPanel.hidden = true;
            previewFrame.src = "about:blank";
            currentPreviewUrl = null;

            statusElement.textContent =
                data.message || "No preview available for this project.";

            return;
        }

        currentPreviewUrl = data.url;

        previewProjectName.textContent = projectPath;
        previewFrame.src = currentPreviewUrl;

        previewPanel.hidden = false;

    } catch (error) {
        console.error("Preview error:", error);
        statusElement.textContent = "Unable to load preview.";
    }
}


async function refreshPreview() {
    if (!currentProject) {
        statusElement.textContent = "Select a project first.";
        return;
    }

    await previewProject(currentProject);
}


/* ----------------------------------
   PREVIEW REQUEST DETECTION
---------------------------------- */

function isPreviewRequest(message) {
    const normalized = message.toLowerCase();

    const previewPhrases = [
        "preview",
        "show preview",
        "open preview",
        "show me the app",
        "run the app",
        "open the app",
        "view the app",
        "see the app"
    ];

    return previewPhrases.some(phrase =>
        normalized.includes(phrase)
    );
}


/* ----------------------------------
   SEND MESSAGE TO AI
---------------------------------- */

async function sendMessage() {
    const message = userInput.value.trim();

    if (!message) {
        return;
    }

    addMessage(message, "user");

    userInput.value = "";
    sendButton.disabled = true;

    statusElement.textContent = "Mini Cursor AI is thinking...";

    const responseContent = addMessage("", "assistant");

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                project: currentProject
            })
        });

        const data = await response.json();

        if (!response.ok && !data.content) {
            throw new Error(data.message || "Request failed.");
        }

        addLog(
            responseContent,
            data.content || "Request completed."
        );

        const actions = Array.isArray(data.actions) ? data.actions : [];
        const results = Array.isArray(data.results) ? data.results : [];

        // Display action results.
        for (let index = 0; index < results.length; index++) {
            const result = results[index];

            if (!result) {
                continue;
            }

            const actionName =
                result.function || actions[index]?.function || "Action";

            const resultMessage =
                result.message || "Action completed.";

            addLog(
                responseContent,
                `${result.success ? "✓" : "✕"} ${actionName}: ${resultMessage}`
            );
        }

        // Display API usage information when available.
        if (data.usage) {
            const usage = data.usage;

            addLog(
                responseContent,
                `API usage: ${usage.input_tokens || 0} input tokens, ` +
                `${usage.output_tokens || 0} output tokens.`
            );

            if (usage.estimated_cost_usd !== undefined) {
                addLog(
                    responseContent,
                    `Estimated cost: $${usage.estimated_cost_usd}`
                );
            }
        }

        // Detect the project returned by the agent or its file actions.
        const detectedProject =
            normalizePath(data.project) ||
            getProjectFromActions(actions);

        if (
            detectedProject &&
            availableProjects.some(
                project => project.path === detectedProject
            )
        ) {
            if (detectedProject !== currentProject) {
                await loadProjects(detectedProject);
            } else if (hasSuccessfulChanges(actions, results)) {
                await loadProjectFiles();
                await previewProject(currentProject);
            }
        } else if (
            currentProject &&
            hasSuccessfulChanges(actions, results)
        ) {
            await loadProjectFiles();
            await previewProject(currentProject);
        }

        // If the user explicitly asks for a preview, refresh it.
        if (isPreviewRequest(message) && currentProject) {
            await previewProject(currentProject);
        }

        statusElement.textContent =
            data.step === "error" ? "Something went wrong." : "Ready";

    } catch (error) {
        console.error("Chat error:", error);

        addLog(
            responseContent,
            `Error: ${error.message}`
        );

        statusElement.textContent = "Request failed.";

    } finally {
        sendButton.disabled = false;
        userInput.focus();
    }
}


/* ----------------------------------
   EVENT LISTENERS
---------------------------------- */

sendButton.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

projectSelect.addEventListener("change", async event => {
    await selectProject(event.target.value, false);
});

refreshProjectsButton.addEventListener("click", async () => {
    await loadProjects(currentProject);
});

refreshFilesButton.addEventListener("click", loadProjectFiles);

refreshPreviewButton.addEventListener("click", refreshPreview);


/* ----------------------------------
   INITIALIZE APPLICATION
---------------------------------- */

document.addEventListener("DOMContentLoaded", async () => {
    const savedProject = sessionStorage.getItem("miniCursorProject");

    await loadProjects(savedProject);
});