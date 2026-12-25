const form = document.querySelector("#chat-form");
const input = document.querySelector("#prompt");
const send = document.querySelector("#send");
const messages = document.querySelector("#messages");
const connection = document.querySelector("#connection");
const memoryToggle = document.querySelector("#memory-toggle");
const memoryState = document.querySelector("#memory-state");
const memoryForm = document.querySelector("#memory-form");
const memoryContent = document.querySelector("#memory-content");
const memoryList = document.querySelector("#memory-list");
const folderForm = document.querySelector("#folder-form");
const folderPath = document.querySelector("#folder-path");
const folderList = document.querySelector("#folder-list");
const fileSearchForm = document.querySelector("#file-search-form");
const fileQuery = document.querySelector("#file-query");
const fileResults = document.querySelector("#file-results");

async function api(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {"Content-Type": "application/json", ...(options.headers || {})}
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}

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

function addItem(container, title, detail, actionLabel, action) {
  const row = document.createElement("div");
  row.className = "saved-item";
  const copy = document.createElement("div");
  copy.className = "saved-copy";
  const heading = document.createElement("strong");
  heading.textContent = title;
  const description = document.createElement("p");
  description.textContent = detail;
  copy.append(heading, description);
  row.append(copy);
  if (actionLabel) {
    const button = document.createElement("button");
    button.className = "text-button danger";
    button.type = "button";
    button.textContent = actionLabel;
    button.addEventListener("click", action);
    row.append(button);
  }
  container.append(row);
}

async function loadMemory() {
  const data = await api("/api/memory");
  memoryToggle.checked = data.enabled;
  memoryState.textContent = data.enabled ? "ON" : "OFF";
  memoryState.classList.toggle("active", data.enabled);
  document.querySelector("#memory-save").disabled = !data.enabled;
  memoryList.replaceChildren();
  if (!data.items.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No saved notes.";
    memoryList.append(empty);
  }
  data.items.forEach(item => {
    const row = document.createElement("div");
    row.className = "saved-item";
    const copy = document.createElement("div");
    copy.className = "saved-copy";
    const heading = document.createElement("strong");
    heading.textContent = "Note #" + item.id;
    const description = document.createElement("p");
    description.textContent = item.content + " · " + item.created_at;
    copy.append(heading, description);
    const actions = document.createElement("div");
    actions.className = "saved-actions";
    const edit = document.createElement("button");
    edit.className = "text-button";
    edit.type = "button";
    edit.textContent = "Edit";
    edit.addEventListener("click", async () => {
      const next = prompt("Edit this saved note:", item.content);
      if (next === null || !next.trim()) return;
      try {
        await api("/api/memory/" + item.id, {
          method: "PUT",
          body: JSON.stringify({content: next.trim()})
        });
        await loadMemory();
      } catch (error) {
        alert(error.message);
      }
    });
    const remove = document.createElement("button");
    remove.className = "text-button danger";
    remove.type = "button";
    remove.textContent = "Delete";
    remove.addEventListener("click", async () => {
      if (!confirm("Delete this saved note?")) return;
      await api("/api/memory/" + item.id, {method: "DELETE"});
      await loadMemory();
    });
    actions.append(edit, remove);
    row.append(copy, actions);
    memoryList.append(row);
  });
}

async function loadFolders() {
  const data = await api("/api/folders");
  folderList.replaceChildren();
  if (!data.items.length) {
    const empty = document.createElement("p");
    empty.className = "muted";
    empty.textContent = "No folders approved.";
    folderList.append(empty);
  }
  data.items.forEach(item => addItem(
    folderList,
    "Folder #" + item.id,
    item.path,
    "Revoke",
    async () => {
      if (!confirm("Revoke STATIC's read-only access to this folder?")) return;
      await api("/api/folders/" + item.id, {method: "DELETE"});
      await loadFolders();
    }
  ));
}

async function checkHealth() {
  try {
    await api("/api/health");
    connection.textContent = "Local core online";
  } catch {
    connection.textContent = "Core connection unavailable";
  }
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message || send.disabled) return;
  addMessage("user", message);
  input.value = "";
  send.disabled = true;
  send.textContent = "Thinking…";
  try {
    const data = await api("/api/chat", {
      method: "POST",
      body: JSON.stringify({message})
    });
    addMessage("assistant", data.answer + (data.memories_used ? "\n\nUsed " + data.memories_used + " saved note(s)." : ""));
  } catch (error) {
    addMessage("assistant", "I couldn't reach the local model. " + error.message);
  } finally {
    send.disabled = false;
    send.innerHTML = 'Send <span aria-hidden="true">↗</span>';
    input.focus();
  }
});

memoryToggle.addEventListener("change", async () => {
  try {
    const result = await api("/api/memory/toggle", {
      method: "POST",
      body: JSON.stringify({enabled: memoryToggle.checked})
    });
    memoryState.textContent = result.enabled ? "ON" : "OFF";
    memoryState.classList.toggle("active", result.enabled);
    document.querySelector("#memory-save").disabled = !result.enabled;
  } catch (error) {
    memoryToggle.checked = !memoryToggle.checked;
    alert(error.message);
  }
});

memoryForm.addEventListener("submit", async event => {
  event.preventDefault();
  const content = memoryContent.value.trim();
  if (!content) return;
  try {
    await api("/api/memory", {method: "POST", body: JSON.stringify({content})});
    memoryContent.value = "";
    await loadMemory();
  } catch (error) {
    alert(error.message);
  }
});

document.querySelector("#memory-clear").addEventListener("click", async () => {
  if (!confirm("Permanently delete every saved STATIC memory note from this PC?")) return;
  await api("/api/memory", {method: "DELETE"});
  await loadMemory();
});

folderForm.addEventListener("submit", async event => {
  event.preventDefault();
  const path = folderPath.value.trim();
  if (!path) return;
  const confirmed = confirm(
    "Grant STATIC read-only access to this folder?\n\n" + path +
    "\n\nSTATIC will search supported text files only. It will not modify files."
  );
  if (!confirmed) return;
  try {
    await api("/api/folders", {
      method: "POST",
      body: JSON.stringify({path, confirmed: true})
    });
    folderPath.value = "";
    await loadFolders();
  } catch (error) {
    alert(error.message);
  }
});

fileSearchForm.addEventListener("submit", async event => {
  event.preventDefault();
  const query = fileQuery.value.trim();
  if (!query) return;
  fileResults.replaceChildren();
  const loading = document.createElement("p");
  loading.className = "muted";
  loading.textContent = "Searching approved folders…";
  fileResults.append(loading);
  try {
    const data = await api("/api/files/search", {
      method: "POST",
      body: JSON.stringify({query})
    });
    fileResults.replaceChildren();
    if (!data.items.length) {
      const empty = document.createElement("p");
      empty.className = "muted";
      empty.textContent = "No matching text files found.";
      fileResults.append(empty);
    }
    data.items.forEach((item, index) => addItem(
      fileResults,
      "Result " + (index + 1),
      item.path + "\n" + item.excerpt
    ));
  } catch (error) {
    fileResults.replaceChildren();
    const failure = document.createElement("p");
    failure.className = "muted";
    failure.textContent = error.message;
    fileResults.append(failure);
  }
});

Promise.all([checkHealth(), loadMemory(), loadFolders()]).catch(error => {
  connection.textContent = "Local core setup required";
  console.error(error);
});
