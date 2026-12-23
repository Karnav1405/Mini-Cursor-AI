
const input = document.getElementById("user-input");
const sendButton = document.getElementById("send-button");
const chatMessages = document.getElementById("chat-messages");
const statusText = document.getElementById("status");

// Preview elements
const previewPanel = document.getElementById("preview-panel");
const previewFrame = document.getElementById("preview-frame");
const previewProjectName = document.getElementById("preview-project-name");
const refreshPreviewButton = document.getElementById("refresh-preview");

let currentPreviewUrl = null;
let currentProject = null;


// Display chat messages
function addMessage(message, type) {
    const messageElement = document.createElement("div");

    messageElement.classList.add("message");
    messageElement.classList.add(
        type === "user" ? "user-message" : "ai-message"
    );

    messageElement.textContent = message;

    chatMessages.appendChild(messageElement);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// Normalize project paths
function normalizePath(path) {
    if (typeof path !== "string" || !path.trim()) {
        return null;
    }

    return path.trim().replace(/\\/g, "/").replace(/^\.\/+/, "");
}


// Detect active project from AI actions
function getProjectFromActions(actions) {
    if (!Array.isArray(actions)) {
        return null;
    }

    // First, look for list_files actions.
    // A listed folder is the project being inspected.
    for (const action of actions) {
        if (!action || !action.input) continue;

        if (action.function === "list_files") {
            const folderPath = normalizePath(action.input.path || ".");

            if (folderPath && folderPath !== ".") {
                return folderPath;
            }
        }
    }

    // Next, look for index.html.
    for (const action of actions) {
        if (!action || !action.input) continue;

        const supportedFunctions = [
            "create_file",
            "write_file",
            "edit_file",
            "read_file"
        ];

        if (!supportedFunctions.includes(action.function)) {
            continue;
        }

        const filePath = normalizePath(action.input.path);

        if (!filePath) continue;

        const parts = filePath.split("/").filter(Boolean);

        if (
            parts.length > 0 &&
            parts[parts.length - 1].toLowerCase() === "index.html"
        ) {
            return parts.length > 1
                ? parts.slice(0, -1).join("/")
                : ".";
        }
    }

    // Finally, use the first file action.
    for (const action of actions) {
        if (!action || !action.input) continue;

        const supportedFunctions = [
            "create_file",
            "write_file",
            "edit_file",
            "read_file"
        ];

        if (!supportedFunctions.includes(action.function)) {
            continue;
        }

        const filePath = normalizePath(action.input.path);

        if (!filePath) continue;

        const parts = filePath.split("/").filter(Boolean);

        return parts.length > 1
            ? parts.slice(0, -1).join("/")
            : ".";
    }

    return null;
}


// Check successful file modifications
function hasSuccessfulChanges(actions, results) {
    if (!Array.isArray(actions) || !Array.isArray(results)) {
        return false;
    }

    const changeFunctions = [
        "create_file",
        "write_file",
        "edit_file"
    ];

    return actions.some((action, index) => {
        const result = results[index];

        return (
            action &&
            changeFunctions.includes(action.function) &&
            result &&
            result.status === "success"
        );
    });
}


// Open project preview
async function previewProject(projectPath) {
    if (!projectPath) {
        addMessage("No active project found. Please select a project first.", "ai");
        return;
    }

    statusText.textContent = "Preparing browser preview...";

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

        if (!response.ok || data.status !== "success") {
            throw new Error(data.message || "Could not load preview.");
        }

        currentProject = projectPath;
        currentPreviewUrl = data.preview_url;

        previewProjectName.textContent = projectPath;

        previewFrame.src =
            currentPreviewUrl +
            (currentPreviewUrl.includes("?") ? "&" : "?") +
            "refresh=" + Date.now();

        previewPanel.hidden = false;

        statusText.textContent = "Project preview is ready.";

        previewPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        statusText.textContent = "Preview error: " + error.message;
        addMessage("Preview error: " + error.message, "ai");
    }
}


// Recognize natural-language preview requests
function isPreviewRequest(message) {
    const normalized = message.trim().toLowerCase();

    return (
        /^(show\s+)?(me\s+)?(the\s+)?preview[?.!\s]*$/.test(normalized) ||
        /^(open|show|display)\s+(me\s+)?(the\s+)?(project\s+)?preview[?.!\s]*$/.test(normalized) ||
        /^preview\s+(of\s+)?(the\s+)?(project|application|app)[?.!\s]*$/.test(normalized) ||
        /^(show|open)\s+(me\s+)?(the\s+)?(project|application|app)[?.!\s]*$/.test(normalized)
    );
}


// Send message to AI Agent
async function sendMessage() {
    const message = input.value.trim();

    if (!message) return;

    addMessage(message, "user");
    input.value = "";

    // Preview requests do not need an AI API call.
    if (isPreviewRequest(message)) {
        if (currentProject) {
            await previewProject(currentProject);
        } else {
            addMessage(
                "No active project is selected. First ask Mini Cursor to inspect an existing project folder.",
                "ai"
            );
        }

        return;
    }

    sendButton.disabled = true;
    statusText.textContent = "AI Agent is thinking...";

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

        if (!response.ok || data.step === "error") {
            throw new Error(data.content || "Request failed.");
        }

        let result = data.content || "";

        // Display file operation results
        if (data.results && data.results.length > 0) {
            result += "\n\n--- FILE OPERATIONS ---\n";

            data.results.forEach(action => {
                result += "\n" +
                    (action.status === "success" ? "SUCCESS: " : "ERROR: ") +
                    action.message;

                if (action.output) {
                    result += "\n" + action.output;
                }

                result += "\n";
            });
        }

        // Display API usage
        if (data.usage) {
            result += "\n--- API USAGE ---\n";
            result += "Input tokens: " + data.usage.input_tokens + "\n";
            result += "Output tokens: " + data.usage.output_tokens + "\n";
            result += "Estimated cost: $" + data.usage.estimated_cost_usd;
        }

        addMessage(result, "ai");

        // Detect project from actions, including list_files.
        const detectedProject = getProjectFromActions(data.actions);

        if (detectedProject !== null) {
            currentProject = detectedProject;
        }

        // Use project path returned by backend if available.
        if (data.project) {
            currentProject = data.project;
        }

        const filesChanged = hasSuccessfulChanges(
            data.actions,
            data.results
        );

        // Open preview after project detection.
        // Refresh preview after successful file modifications.
        if (
            currentProject &&
            (detectedProject !== null || filesChanged)
        ) {
            await previewProject(currentProject);
        } else {
            statusText.textContent = "Response received.";
        }

    } catch (error) {
        addMessage("Error: " + error.message, "ai");
        statusText.textContent = "Something went wrong.";

    } finally {
        sendButton.disabled = false;
        input.focus();
    }
}


// Manual preview refresh
refreshPreviewButton.addEventListener("click", function() {
    if (currentProject) {
        previewProject(currentProject);
    }
});


// Send button
sendButton.addEventListener("click", sendMessage);


// Enter key to send
input.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});
