document.addEventListener("DOMContentLoaded", () => {
    const chatForm = document.getElementById("chat-form");
    const promptInput = document.getElementById("prompt-input");
    const chatMessages = document.getElementById("chat-messages");
    const fileInput = document.getElementById("file-input");
    const fileNameDisplay = document.getElementById("file-name-display");
    const newChatBtn = document.getElementById("new-chat-btn");

    function addMessage(text, sender) {
        const messageDiv = document.createElement("div");
        messageDiv.className = `message ${sender}`;
        messageDiv.innerHTML = `<p>${text.replace(/\n/g, '<br>')}</p>`;
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return messageDiv;
    }

    // ✅ FIXED: This function now ONLY clears the scrolling message area.
    function clearChat() {
        chatMessages.innerHTML = '';
    }
    
    // The "New Chat" button now just calls clearChat.
    newChatBtn.addEventListener('click', clearChat);

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            fileNameDisplay.textContent = `File selected: ${fileInput.files[0].name}`;
        } else {
            fileNameDisplay.textContent = '';
        }
    });

    chatForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const prompt = promptInput.value.trim();
        const file = fileInput.files[0];

        if (!prompt && !file) return;

        let userMessage = prompt;
        if (file) {
            userMessage += `\n[File: ${file.name}]`;
        }
        addMessage(userMessage, "user");
        
        promptInput.value = "";
        fileInput.value = null;
        fileNameDisplay.textContent = "";

        const loadingMessage = addMessage("Thinking...", "bot");

        const formData = new FormData();
        formData.append("prompt", prompt);
        if (file) {
            formData.append("file", file);
        }

        try {
            const response = await fetch("/analyze", {
                method: "POST",
                body: formData,
            });

            if (!response.ok) {
                throw new Error(`Server error: ${response.statusText}`);
            }

            const data = await response.json();
            loadingMessage.innerHTML = `<p>${data.analysis}</p>`;
        } catch (error) {
            console.error("Error:", error);
            loadingMessage.innerHTML = `<p>⚠️ Error: Could not get a response. ${error.message}</p>`;
        }
    });

    // No need to initialize chat with a message anymore, as it's now part of the HTML.
});