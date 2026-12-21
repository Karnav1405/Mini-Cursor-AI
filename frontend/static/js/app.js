async function checkBackend() {

    const statusElement = document.getElementById("connection-status");

    try {

        const response = await fetch("/api/health");

        const data = await response.json();

        statusElement.textContent = data.message;

        statusElement.style.color = "#4ade80";

    } catch (error) {

        statusElement.textContent = "Backend connection failed.";

        statusElement.style.color = "#f87171";

        console.error(error);

    }

}

checkBackend();