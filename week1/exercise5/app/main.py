import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()

client = OpenAI(
    base_url=os.getenv("OPENAI_ENDPOINT", "http://localhost:8080/v1"),
    api_key=os.getenv("OPENAI_API_KEY", "none"),
)
MODEL = os.getenv("MODEL", "local")

app = FastAPI(title="EASY-CHATGPT")


class ChatRequest(BaseModel):
    messages: list[dict]


@app.post("/api/chat")
def chat(req: ChatRequest):
    request = {"model": MODEL, "messages": req.messages}
    resp = client.chat.completions.create(**request)
    return {
        "reply": resp.choices[0].message.content,
        "request": request,
        "usage": resp.usage.model_dump() if resp.usage else None,
        "finish_reason": resp.choices[0].finish_reason,
    }


app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static"), html=True))
