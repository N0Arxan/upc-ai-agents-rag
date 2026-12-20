# Week 1 – Exercise 5: EASY-CHATGPT

**Arshan H. Zadeh** · GitHub: [github.com/N0Arxan/upc-ai-agents-rag-week1](https://github.com/N0Arxan/upc-ai-agents-rag-week1) · Code: [week1/exercise5](https://github.com/N0Arxan/upc-ai-agents-rag-week1/tree/main/week1/exercise5) (the README says how to run it)

![EASY-CHATGPT with the context view](screenshots/ex5-chat-context.png)

## What I built
- **FastAPI backend as a proxy:** the page never calls the model directly. Config (endpoint, key, model) is only in .env.
- **Plain HTML + CSS + JavaScript** page. Answers are rendered as markdown, and the **context view** shows the full request and the tokens of every turn. In the screenshot you can see the prompt go from 17 to 112 tokens, because the whole chat is sent again every turn.
- **3 versions, one commit each:** baseline (wait for the full answer), streaming (server-sent events, the text types out live) and vision (📎 to attach an image; one image costs about 1,000 tokens).
- Runs with **docker compose up** on port 6661 (I tested a fresh clone: it worked the first time). The model in the app is Ministral-3 14B on llama.cpp, on my MacBook (M4, 24 GB).

## Which model drove the coding agent, and why
- I used **Claude Code with Claude Opus 5.5** instead of OpenCode. The exercise says a small model can't build real software, and Opus is one of the strongest agentic models. It tested each version with curl and Docker before the next one.

## One thing the agent got wrong, and how I caught it
- I stopped the model (pkill llama-server) in the middle of a chat. The page stayed on "*thinking...*" forever, one answer was cut in half, and the failed question stayed in the context. The agent had written **no error handling** at all.
- I asked for a fix: now the backend catches the error (also in the middle of a stream) and the page shows it in red and drops the failed question.

<div class="row"><img src="screenshots/ex5-bug-stuck.png"><img src="screenshots/ex5-bug-fixed.png"></div>

**Next:** I want it to answer questions about **my own documents**, not only what the model learned in training.
