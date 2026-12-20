# Week 2 – Exercise 1: EASY-ASSISTANT

Arshan H. Zadeh · code in [exercise1](exercise1) · one-page PDF: [W2-Ex1-report.pdf](W2-Ex1-report.pdf)

## What I did
1. Read and ran the professor's `single-file-rag` demo with Ministral-3 14B on llama.cpp. Real run: 228 → 254 → 282 prompt tokens over three questions, and "Who is the CEO of Tesla?" got *"The context does not provide information..."*.
2. Copied my EASY-CHATGPT from Week 1 and added **assistants**: name, system prompt, prompt template with `{context}` and `{user_input}`, and one .txt document. They are saved in `data/assistants.json`.
3. On every turn the backend puts the whole document into `{context}`. The history keeps only the plain questions and answers, so the file is not piled up.
4. The context view shows the filled-in prompt, the full request and the tokens of every turn.

## The assistant
- Name: Bike shop helper
- Document: [montseny-bikes.txt](exercise1/docs/montseny-bikes.txt) (a made-up shop, 866 chars)
- System prompt: `You are a helpful assistant. Be short and clear.`
- Template:
```
Use only the information in the context below to answer the question.
If the answer is not in the context, say that you do not know.

Context:
----
{context}
----

Question: {user_input}
```

## Correct answer
"How much is the electric bike?" → *The electric bike (Tordera) costs 2,390 euros.* — prompt 340 + completion 18 tokens.

![correct](screenshots/ex1-correct.png)

## Failure
"What is the capital of Japan?" → *I do not know.* · "How much does the Tordera weigh?" → *Do not know.*

This is useful: it shows the assistant only uses my document, not its training, and it doesn't make up a weight.

![fail](screenshots/ex1-fail.png)

## prompt_tokens
340 prompt tokens for a 6-word question. Almost all of it is the document, sent again every turn. With a big document every question would cost thousands of tokens and soon not fit in the context window, so next week I need to send only the useful parts.

## Things I caught
- The "New assistant" form was broken: all fields in one row. The old CSS rule `form { display: flex }` from the chat box hit every form. Fixed by scoping it to `#form`.
- The browser sends textarea line breaks as `\r\n`, and they showed up in the request. Now the backend cleans them when an assistant is created.
