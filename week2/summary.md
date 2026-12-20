# Week 2 – Exercise 1: EASY-ASSISTANT

**Arshan H. Zadeh** · GitHub: [github.com/N0Arxan/upc-ai-agents-rag](https://github.com/N0Arxan/upc-ai-agents-rag) · Code: [week2/exercise1](https://github.com/N0Arxan/upc-ai-agents-rag/tree/main/week2/exercise1) · Model in the app: Ministral-3 14B on llama.cpp (MacBook M4, 24 GB) · Coding agent: Claude Code with Claude Opus 5.5

## The assistant I built
- **Name:** Bike shop helper. **Document:** docs/montseny-bikes.txt, a made-up bike shop in Sant Celoni (866 chars). I invented it so the model can't know it from training.
- **System prompt:** *You are a helpful assistant. Be short and clear.*
- **Prompt template:** *Use only the information in the context below to answer the question. If the answer is not in the context, say that you do not know. Context: ---- {context} ---- Question: {user_input}*
- Assistants are saved in a JSON file. The backend fills the template on every turn, and the context view shows the filled-in prompt and the tokens.

<div class="row"><img src="screenshots/ex1-correct.png"><img src="screenshots/ex1-fail.png"></div>

## Correct answer and failure
- **Left:** "How much is the electric bike?" → *The Tordera costs 2,390 euros.* Correct, straight from my file.
- **Right:** "What is the capital of Japan?" and "How much does the Tordera weigh?" → *I do not know.* The model surely knows Tokyo, but it still refused.
- **Why this failure is useful:** it proves the assistant answers only from my document and not from its training, so it doesn't invent things (like a weight that isn't written anywhere).

## prompt_tokens
- I saw **prompt_tokens = 340** for a 6-word question. Almost all of it is the document, sent again on every turn.
- **Why it doesn't scale:** with a big document (a manual, a whole website) every question would cost thousands of tokens, get slow and expensive, and soon not fit in the context window. Next week I need to send only the parts that matter.

## One thing I caught
- The first "New assistant" form was totally broken (all fields squeezed in one row). A CSS rule for the chat box was hitting every form. I told the agent and it fixed it.
