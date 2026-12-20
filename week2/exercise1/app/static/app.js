const messages = [];
let assistantId = null;

const box = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");
const imageInput = document.getElementById("image");

function addBubble(role, text, image) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  if (role === "assistant") div.innerHTML = marked.parse(text);
  else div.textContent = text;
  if (image) {
    const img = document.createElement("img");
    img.src = image;
    div.appendChild(img);
  }
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
  return div;
}

function showContext(request, usage) {
  // base64 images are huge, so only show the start of them
  const short = JSON.stringify(request, (k, v) =>
    k === "url" && v.startsWith("data:") ? v.slice(0, 40) + `... (${v.length} chars)` : v, 2);
  document.getElementById("request").textContent = short;
  const last = request.messages[request.messages.length - 1].content;
  document.getElementById("filled").textContent = typeof last === "string" ? last : last[0].text;
  document.getElementById("stats").textContent = `${request.messages.length} messages sent to the model`;
  if (usage) {
    const li = document.createElement("li");
    li.textContent = `prompt ${usage.prompt_tokens} + completion ${usage.completion_tokens} = ${usage.total_tokens}`;
    document.getElementById("tokens").appendChild(li);
  }
}

async function post(url) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ assistant_id: assistantId, messages }),
  });
  if (!res.ok && res.status !== 502) throw new Error((await res.json()).detail);
  return res;
}

function readImage(file) {
  return new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.readAsDataURL(file);
  });
}

async function send(text) {
  const file = imageInput.files[0];
  if (file) {
    const image = await readImage(file);
    messages.push({ role: "user", content: [
      { type: "text", text },
      { type: "image_url", image_url: { url: image } },
    ] });
    addBubble("user", text, image);
    imageInput.value = "";
    imageInput.parentElement.classList.remove("has-file");
  } else {
    messages.push({ role: "user", content: text });
    addBubble("user", text);
  }
  const bubble = addBubble("assistant", "_thinking..._");
  try {
    await getReply(bubble);
  } catch (err) {
    // drop the failed question, so it is not sent again without an answer
    messages.pop();
    bubble.classList.add("error");
    bubble.textContent = "⚠️ " + err.message;
  }
}

async function getReply(bubble) {
  if (!document.getElementById("stream").checked) {
    const data = await (await post("/api/chat")).json();
    if (data.error) throw new Error(data.error);
    bubble.innerHTML = marked.parse(data.reply);
    messages.push({ role: "assistant", content: data.reply });
    showContext(data.request, data.usage);
    return;
  }

  const reader = (await post("/api/chat/stream")).body.getReader();
  const decoder = new TextDecoder();
  let reply = "";
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    // SSE events end with a blank line; keep any half event for the next read
    const events = buffer.split("\n\n");
    buffer = events.pop();
    for (const ev of events) {
      const data = JSON.parse(ev.replace(/^data: /, ""));
      if (data.error) throw new Error(data.error);
      if (data.delta) {
        reply += data.delta;
        bubble.innerHTML = marked.parse(reply);
        box.scrollTop = box.scrollHeight;
      }
      if (data.done) {
        messages.push({ role: "assistant", content: reply });
        showContext(data.request, data.usage);
      }
    }
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  send(text);
});

imageInput.addEventListener("change", () => {
  imageInput.parentElement.classList.toggle("has-file", imageInput.files.length > 0);
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    form.requestSubmit();
  }
});

// ---- assistants ----

function resetChat(id, title) {
  assistantId = id;
  messages.length = 0;
  box.innerHTML = "";
  document.getElementById("tokens").innerHTML = "";
  document.getElementById("filled").textContent = "-";
  document.getElementById("request").textContent = "{}";
  document.getElementById("stats").textContent = "No messages yet.";
  document.getElementById("title").textContent = title;
  document.querySelectorAll("#assistants li").forEach((li) =>
    li.classList.toggle("active", li.dataset.id === String(id)));
}

async function loadAssistants() {
  const list = await (await fetch("/api/assistants")).json();
  const ul = document.getElementById("assistants");
  ul.innerHTML = "";
  const items = [{ id: null, name: "Plain chat", filename: "no document" }, ...list];
  for (const a of items) {
    const li = document.createElement("li");
    li.dataset.id = String(a.id);
    li.innerHTML = `<b></b><small></small>`;
    li.querySelector("b").textContent = a.name;
    li.querySelector("small").textContent = a.id ? `${a.filename} · ${a.document_chars} chars` : a.filename;
    li.onclick = () => resetChat(a.id, a.id ? a.name : "Plain chat");
    if (a.id) {
      const del = document.createElement("button");
      del.textContent = "×";
      del.title = "Delete";
      del.onclick = async (e) => {
        e.stopPropagation();
        if (!confirm(`Delete "${a.name}"?`)) return;
        await fetch(`/api/assistants/${a.id}`, { method: "DELETE" });
        if (assistantId === a.id) resetChat(null, "Plain chat");
        loadAssistants();
      };
      li.appendChild(del);
    }
    ul.appendChild(li);
  }
  document.querySelectorAll("#assistants li").forEach((li) =>
    li.classList.toggle("active", li.dataset.id === String(assistantId)));
  return list;
}

document.getElementById("new-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const err = document.getElementById("new-error");
  err.textContent = "";
  const res = await fetch("/api/assistants", { method: "POST", body: new FormData(e.target) });
  const data = await res.json();
  if (!res.ok) {
    err.textContent = data.detail;
    return;
  }
  e.target.reset();
  document.getElementById("new-box").open = false;
  await loadAssistants();
  resetChat(data.id, data.name);
});

loadAssistants();
