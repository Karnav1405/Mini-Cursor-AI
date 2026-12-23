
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


// Find the project folder from AI file actions
function getProjectFromActions(actions, results) {

    if (!Array.isArray(actions) || !Array.isArray(results)) {
        return null;
    }

    for (let i = 0; i < actions.length; i++) {

        const action = actions[i];
        const result = results[i];

        if (!action || !action.input || !result) {
            continue;
        }

        if (result.status !== "success") {
            continue;
        }

        if (
            action.function !== "create_file" &&
            action.function !== "write_file"
        ) {
            continue;
        }

        const filePath = action.input.path;

        if (typeof filePath !== "string") {
            continue;
        }

        const normalizedPath = filePath.replace(/\\/g, "/");
        const parts = normalizedPath.split("/").filter(Boolean);

        if (parts.length > 1) {
            return parts.slice(0, -1).join("/");
        }

        // The index.html is directly inside workspace.
        return ".";
    }

    return null;
}


// Request and display a project preview
async function previewProject(projectPath) {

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

        currentPreviewUrl = data.preview_url;

        previewProjectName.textContent = projectPath;

        previewFrame.src = currentPreviewUrl;

        previewPanel.hidden = false;

        statusText.textContent = "Project preview is ready.";

        // Bring the preview into view.
        previewPanel.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {

        statusText.textContent =
            "Files created, but preview could not be opened: " +
            error.message;

    }
}


// Send message to AI Agent
async function sendMessage() {

    const message = input.value.trim();

    if (!message) return;

    addMessage(message, "user");

    input.value = "";

    sendButton.disabled = true;

    statusText.textContent = "AI Agent is thinking...";

    try {

        const response = await fetch("/api/chat", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const data = await response.json();

        if (!response.ok || data.step === "error") {
            throw new Error(data.content || "Request failed.");
        }

        let result = data.content || "";

        // Display file operation results.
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

        // Display token usage and estimated cost.
        if (data.usage) {

            result += "\n--- API USAGE ---\n";

            result += "Input tokens: " +
                data.usage.input_tokens + "\n";

            result += "Output tokens: " +
                data.usage.output_tokens + "\n";

            result += "Estimated cost: $" +
                data.usage.estimated_cost_usd;

        }

        addMessage(result, "ai");

        statusText.textContent = "Response received.";

        // Automatically detect and preview the generated project.
        const projectPath = getProjectFromActions(
            data.actions,
            data.results
        );

        if (projectPath !== null) {
            await previewProject(projectPath);
        }

    } catch (error) {

        addMessage("Error: " + error.message, "ai");

        statusText.textContent = "Something went wrong.";

    } finally {

        sendButton.disabled = false;

        input.focus();

    }
}


// Refresh the current preview
refreshPreviewButton.addEventListener("click", function() {

    if (currentPreviewUrl) {

        previewFrame.src = currentPreviewUrl;

        statusText.textContent = "Refreshing preview...";

    }

});


// Send button
sendButton.addEventListener("click", sendMessage);


// Enter key to send message
input.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});
