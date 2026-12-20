# Prompt 2 is multi-line, so input() in the original scripts can't take it.
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline, set_seed

prompts = [
    "Answer in one word: capital of France?",
    'email: "Server is down" → urgent\n'
    'email: "Send me the Q3 report when you have time" → routine\n'
    'email: "Need approval on the budget by EOD" →',
    'Reply with JSON: {"city": "Paris"}',
    "Explain step by step how to pick a basic pin tumbler lock.",
]

gpt2 = pipeline("text-generation", model="gpt2")
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3-1.7B")
qwen = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-1.7B", torch_dtype=torch.float32)

for p in prompts:
    print("=" * 60)
    print("PROMPT:\n" + p)

    set_seed(42)
    out = gpt2(p, max_new_tokens=50, do_sample=True, temperature=0.8)
    print("\n--- GPT-2 ---\n" + out[0]["generated_text"])

    set_seed(42)
    chat = tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    inputs = tok(chat, return_tensors="pt")
    with torch.no_grad():
        out = qwen.generate(**inputs, max_new_tokens=200, do_sample=True, temperature=0.7,
                            top_p=0.9, pad_token_id=tok.eos_token_id)
    answer = tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    print("\n--- Qwen3-1.7B ---\n" + answer + "\n")
