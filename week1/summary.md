# Week 1 – Exercises 1 to 4

**Arshan H. Zadeh**<br>
GitHub: [github.com/N0Arxan/upc-ai-agents-rag-week1](https://github.com/N0Arxan/upc-ai-agents-rag-week1) – all the code, outputs and screenshots are there, and the long version of this report is in [week1/report.md](https://github.com/N0Arxan/upc-ai-agents-rag-week1/blob/main/week1/report.md).

I did everything on my MacBook (Apple M4, 24 GB). For exercises 3 and 4 I used llama.cpp instead of Ollama. Ollama actually runs llama.cpp inside, so I wanted to try the engine directly: it felt faster, I could choose the exact model file myself, and it has the same OpenAI-style API, so the professor's code still worked.

## Exercise 1 – Tokenize

The demo sentence is 9 tokens with GPT-2. For my language I used Catalan: the same paragraph was 60 tokens in Catalan and 38 in English, so a **+57.9% penalty**. I didn't expect that much. GPT-2 cuts Catalan words into small pieces, for example "llenguatge" becomes ll + engu + at + ge, so writing in Catalan costs more and uses more of the context.

GPT-2 and BERT disagree a lot on code. Python (26 vs 22): GPT-2 counts every space of the indentation and BERT just ignores spaces. JSON (36 vs 45): here BERT is worse because it splits every quote, colon and comma, while GPT-2 already knows pieces like {" from the internet. Regex (41 vs 44): almost the same, both do about one token per symbol because regex is strange text. Whitespace (20 vs 5): the biggest difference, BERT throws away all the tabs and new lines, so you can't get the original code back (really bad for Python).

## Exercise 2 – Base vs aligned

I gave the same 4 prompts to GPT-2 and Qwen3-1.7B (I wrote a small script because one prompt has 3 lines). **Capital of France:** GPT-2 just kept writing random text, Qwen said "Paris." **Email labels:** GPT-2 got the idea but invented a new label ("emergency") and repeated lines, Qwen said "urgent". **JSON:** GPT-2 wrote something like broken code, Qwen gave correct JSON. **Lock picking:** GPT-2 wrote steps that make no sense. Qwen was funny: it thought "pick" means "choose" and gave me a guide to buy a lock.

How I understand the alignment stack: pretraining gives the model the knowledge, but it only knows how to continue text. SFT teaches it to be an assistant (answer the question, use the format, stop). RLHF makes the answers nicer for people and more careful. The knowledge is almost the same, but the behaviour changes completely.

## Exercise 3 – A model on my own laptop

I ran Ministral-3 14B (4-bit, 8.2 GB) with llama-server, around 12–13 tokens per second, with no internet. It wrote a good email, found my made-up rules (reverse the word, n²+1), gave only JSON when I asked, answered in Catalan and Persian, and wrote a small palindrome function. It only remembers things inside the same chat: I made it talk like a pirate, and in a new chat it was normal again.

What surprised me: it answered one number puzzle in French, I don't know why, and sometimes it corrects itself in the middle of an answer. Where it failed: it said "strawberry" has 2 r's (it's 3), it got 3847 × 2961 wrong but looked very sure, and the worst one: I asked about a paper that doesn't exist and it invented a full summary of it. At least it said it doesn't know who won the 2030 World Cup.

## Exercise 4 – Calling the model from code

Same model, same laptop. I didn't touch call.py or call.sh, I only changed the address in .env to localhost:8080. call.py answered "Hello there—how can I help?" with 17 tokens in, 9 out and finish reason "stop", and call.sh gave the same answer as raw JSON (full outputs in exercise4/output.txt). With temperature 0.0 I got the exact same answer 3 times, with 1.5 it was different every time. Then I started Qwen3-1.7B on another port, changed only .env, and the same code worked ("Hello."). This works because the code just sends a normal chat completions request that every server understands (Ollama, llama.cpp, OpenAI…), so .env decides which model answers.
