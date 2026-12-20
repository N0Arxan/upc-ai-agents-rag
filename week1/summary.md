# Week 1 · Exercises 1–4

**Arshan H. Zadeh** · no partner · Repo: [github.com/N0Arxan/upc-ai-agents-rag-week1](https://github.com/N0Arxan/upc-ai-agents-rag-week1)<br>
Machine: Apple M4, 24 GB. Exercises 3–4 use **llama.cpp** instead of Ollama: it is the engine inside Ollama, without the extra layer (faster, more control, same OpenAI API).<br>
**Full report with all outputs and screenshots:** [`week1/report.md`](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/report.md)

## Ex 1 — Tokenize · [`week1/exercise1`](https://github.com/N0Arxan/upc-ai-agents-rag-week1/tree/main/week1/exercise1)
- Demo sentence: **9 tokens** (gpt2). Catalan vs English: 60 vs 38 → **penalty +57.9 %**; Catalan words get cut (llenguatge → ll·engu·at·ge).
- **Python** 26 vs 22: GPT-2 counts every indent space, BERT drops whitespace. **JSON** 36 vs 45: BERT splits every `"` `:` `,`, GPT-2 has merged pieces like `{"`. **Regex** 41 vs 44: closest, both go almost one token per symbol (rare text). **Whitespace** 20 vs 5: biggest gap, BERT deletes tabs/newlines, so it can't rebuild code.

## Ex 2 — Base vs aligned · [`exercise2/output.txt`](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise2/output.txt)
1. **Instruction:** GPT-2 just continues the text like a forum post; Qwen answers "Paris."
2. **Few-shot:** GPT-2 gets the pattern but invents "emergency" and repeats lines; Qwen says "urgent" and stops.
3. **JSON:** GPT-2 writes fake code; Qwen gives valid JSON (inside a markdown block).
4. **Lock picking:** GPT-2 writes nonsense steps; Qwen didn't refuse, but read "pick" as "choose" and wrote a buying guide.

**Alignment stack:** pretraining gives knowledge but the model only continues text; SFT teaches the assistant role (answer, follow the format, stop); RLHF/preference tuning pushes it towards answers people prefer and makes it careful with risky topics. It changes the *behaviour*, not the knowledge.

## Ex 3 — Local model · [`exercise3/chat-log.md`](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise3/chat-log.md)
Ministral-3 14B (Q4_K_M, 8.2 GB) on `llama-server`, about 12–13 tokens/s.

- **Could:** write an email with no examples, find my made-up rules (reverse word, n²+1), give only JSON, answer in Catalan and Persian, write a palindrome function, remember inside one chat only.
- **Surprised me:** it answered a number puzzle in French; it corrected itself in the middle of an answer; it added a JSON field I didn't ask for.
- **Confidently wrong:** "strawberry" has 2 r's; 3847×2961 = 11,366,967 (real: 11,390,967); it invented a whole paper that doesn't exist. But it said it doesn't know the 2030 World Cup.

## Ex 4 — Call from code · [`exercise4/output.txt`](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise4/output.txt)
Ministral-3 14B on llama.cpp, M4 24 GB. Code unchanged, only `.env` → `http://localhost:8080/v1`.

- `call.py`: "Hello there—how can I help?", usage 17 in / 9 out, `finish_reason: stop`. `call.sh`: same JSON format, "Hello, how can I assist you today?", 17 / 10.
- **Temperature** 0.0: the same answer 3 of 3 times. 1.5: a different answer every time.
- **Same code, other model:** Qwen3-1.7B on another port answered "Hello." (25 prompt tokens: other tokenizer).
- **Why:** the code only sends a standard `/v1/chat/completions` JSON request; the server in `.env` decides which model answers.
