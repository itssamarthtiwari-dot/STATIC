const form = document.querySelector("#chat-form");
const input = document.querySelector("#prompt");
const send = document.querySelector("#send");
const messages = document.querySelector("#messages");
const connection = document.querySelector("#connection");

function addMessage(role, text) {
  const article = document.createElement("article");
  article.className = "message " + role;
  const speaker = document.createElement("span");
  speaker.className = "speaker";
  speaker.textContent = role === "user" ? "YOU" : "STATIC";
  const body = document.createElement("p");
  body.textContent = text;
  article.append(speaker, body);
  messages.append(article);
  messages.scrollTop = messages.scrollHeight;
}

async function checkHealth() {
  try {
    const response = await fetch("/api/health");
    if (!response.ok) throw new Error("Core unavailable");
    connection.textContent = "Local core online";
  } catch {
    connection.textContent = "Core connection unavailable";
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message || send.disabled) return;
  addMessage("user", message);
  input.value = "";
  send.disabled = true;
  send.textContent = "Thinking…";
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({message})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Request failed");
    addMessage("assistant", data.answer);
  } catch (error) {
    addMessage("assistant", "I couldn't reach the local model. " + error.message);
  } finally {
    send.disabled = false;
    send.innerHTML = 'Send <span aria-hidden="true">↗</span>';
    input.focus();
  }
});

checkHealth();
