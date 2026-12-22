
const input = document.getElementById("user-input");
const sendButton = document.getElementById("send-button");
const chatMessages = document.getElementById("chat-messages");
const statusText = document.getElementById("status");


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

    } catch (error) {

        addMessage("Error: " + error.message, "ai");

        statusText.textContent = "Something went wrong.";

    } finally {

        sendButton.disabled = false;

        input.focus();

    }
}


sendButton.addEventListener("click", sendMessage);


input.addEventListener("keydown", function(event) {

    if (event.key === "Enter" && !event.shiftKey) {

        event.preventDefault();

        sendMessage();

    }

});
