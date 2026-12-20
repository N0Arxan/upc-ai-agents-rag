import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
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


@app.post("/api/chat/stream")
def chat_stream(req: ChatRequest):
    request = {"model": MODEL, "messages": req.messages, "stream": True,
               "stream_options": {"include_usage": True}}

    def events():
        usage = None
        for chunk in client.chat.completions.create(**request):
            if chunk.usage:
                usage = chunk.usage.model_dump()
            if chunk.choices and chunk.choices[0].delta.content:
                yield f"data: {json.dumps({'delta': chunk.choices[0].delta.content})}\n\n"
        yield f"data: {json.dumps({'done': True, 'request': request, 'usage': usage})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static"), html=True))
