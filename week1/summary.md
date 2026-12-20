# Week 1 – Exercises 1 to 4

**Arshan H. Zadeh** · GitHub: [github.com/N0Arxan/upc-ai-agents-rag-week1](https://github.com/N0Arxan/upc-ai-agents-rag-week1)<br>
Machine: MacBook, Apple M4, 24 GB. For exercises 3 and 4 I used llama.cpp instead of Ollama: Ollama runs llama.cpp inside, so I used the engine directly (faster, I choose the model file myself, same OpenAI API).<br>
Full report with all outputs and screenshots: [week1/report.md](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/report.md)

## Exercise 1 – Tokenize ([exercise1](https://github.com/N0Arxan/upc-ai-agents-rag-week1/tree/main/week1/exercise1))
- Demo sentence: **9 tokens** (GPT-2). Catalan vs English: 60 vs 38 tokens, so **+57.9% penalty**. Catalan words get cut into pieces (llenguatge → ll·engu·at·ge).
- **Python** 26 vs 22: GPT-2 counts every indent space, BERT ignores spaces. **JSON** 36 vs 45: BERT splits every quote, colon and comma. **Regex** 41 vs 44: almost the same, about one token per symbol. **Whitespace** 20 vs 5: biggest gap, BERT deletes tabs and new lines, so the code can't be rebuilt.

## Exercise 2 – Base vs aligned ([output](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise2/output.txt))
1. **Instruction:** GPT-2 just continues the text; Qwen answers "Paris."
2. **Few-shot:** GPT-2 gets the pattern but invents "emergency" and repeats lines; Qwen says "urgent".
3. **JSON:** GPT-2 writes broken code; Qwen gives valid JSON.
4. **Lock picking:** GPT-2 writes nonsense steps; Qwen didn't refuse, but read "pick" as "choose" and wrote a buying guide (this surprised me).

**Alignment stack:** pretraining gives the knowledge, but the model only continues text. SFT teaches it to be an assistant (answer, follow the format, stop). RLHF makes the answers nicer and more careful. The behaviour changes, not the knowledge.

## Exercise 3 – Model on my laptop ([chat log](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise3/chat-log.md))
Ministral-3 14B (4-bit, 8.2 GB) on llama-server, about 12–13 tokens/s, no internet.

- **Could:** write an email, find my made-up rules (reverse word, n²+1), give only JSON, answer in Catalan and Persian, write a palindrome function, remember only inside the same chat.
- **Surprised me:** it answered a number puzzle in French, and it corrected itself in the middle of an answer.
- **Confidently wrong:** "strawberry" has 2 r's (it's 3); 3847 × 2961 = 11,366,967 (real: 11,390,967); it invented a whole paper that doesn't exist.

## Exercise 4 – Call from code ([output](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/exercise4/output.txt))
Ministral-3 14B on llama.cpp, same laptop. Code not changed, only .env → localhost:8080.

- **call.py:** "Hello there—how can I help?", 17 tokens in / 9 out, finish reason "stop". **call.sh:** same JSON, "Hello, how can I assist you today?".
- **Temperature:** 0.0 gave the same answer 3 times; 1.5 gave a different one every time.
- **Other model:** Qwen3-1.7B on another port answered "Hello." with the same code.
- **Why:** the code only sends a standard chat completions request, so .env decides which model answers.
