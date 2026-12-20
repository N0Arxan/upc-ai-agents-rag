# EASY-CHATGPT (Week 1 · Exercise 5)

A small chatbot server. The browser talks to a FastAPI backend, and the backend talks to the model through the OpenAI-compatible API. The page also has a **context view**: the full request sent to the model and the tokens of every turn.

## Run it

1. Start a model on your machine (any OpenAI-compatible server). I used llama.cpp:
   ```bash
   llama-server -hf bartowski/mistralai_Ministral-3-14B-Instruct-2512-GGUF:Q4_K_M --port 8080 -c 16384 --jinja
   ```
   (Ollama works too, see `.env.example`.)
2. Configure and start:
   ```bash
   cp .env.example .env     # edit if your model is somewhere else
   docker compose up --build
   ```
3. Open http://localhost:6661

## Versions

1. **Baseline** – `/api/chat` waits for the whole answer (untick *streaming* in the page).
2. **Streaming** – `/api/chat/stream` relays the model's stream to the browser with server-sent events.
3. **Vision** – click 📎 to attach an image. It is sent with the question, so you need a vision model (Ministral-3 14B is one).

## Files

- `app/main.py` – FastAPI backend (the proxy to the model)
- `app/static/` – frontend in plain HTML + CSS + JavaScript (`marked.min.js` renders markdown)
- `docker-compose.yml`, `Dockerfile` – run everything with one command
- `.env.example` – config (endpoint, key, model). The real `.env` is never committed.
