# EASY-ASSISTANT (Week 2 · Exercise 1)

My EASY-CHATGPT from Week 1, extended with **assistants**. An assistant has a name, a system prompt, a prompt template with two gaps (`{context}` and `{user_input}`) and one plain-text document. On every turn the backend puts the **whole document** into `{context}` and the question into `{user_input}`. This is the simplest possible RAG.

The context view shows the filled-in prompt and the tokens of every turn, so you can see the whole file being sent again each time.

## Run it

1. Start a model on your machine (any OpenAI-compatible server). I used llama.cpp:
   ```bash
   llama-server -hf bartowski/mistralai_Ministral-3-14B-Instruct-2512-GGUF:Q4_K_M --port 8080 -c 16384 --jinja
   ```
2. Configure and start:
   ```bash
   cp .env.example .env
   docker compose up --build
   ```
3. Open http://localhost:6662, click **+ New assistant**, upload a .txt file (there is an example in `docs/montseny-bikes.txt`) and chat.

## Notes

- Assistants are saved in `data/assistants.json` (a Docker volume, not committed).
- The chat history keeps only the plain questions and answers. Only the newest question gets the document, so the file is not piled up in the history.
- "Plain chat" is still there: the old EASY-CHATGPT without a document. Streaming and images also still work.
