const messages = [{ role: "system", content: "You are a helpful assistant." }];

const box = document.getElementById("messages");
const form = document.getElementById("form");
const input = document.getElementById("input");

function addBubble(role, text) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  if (role === "assistant") div.innerHTML = marked.parse(text);
  else div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
  return div;
}

function showContext(request, usage) {
  document.getElementById("request").textContent = JSON.stringify(request, null, 2);
  document.getElementById("stats").textContent = `${messages.length} messages in the context`;
  if (usage) {
    const li = document.createElement("li");
    li.textContent = `prompt ${usage.prompt_tokens} + completion ${usage.completion_tokens} = ${usage.total_tokens}`;
    document.getElementById("tokens").appendChild(li);
  }
}

function post(url) {
  return fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages }),
  });
}

async function send(text) {
  messages.push({ role: "user", content: text });
  addBubble("user", text);
  const bubble = addBubble("assistant", "_thinking..._");

  if (!document.getElementById("stream").checked) {
    const data = await (await post("/api/chat")).json();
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

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    form.requestSubmit();
  }
});
