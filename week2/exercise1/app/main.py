import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import JSONResponse, StreamingResponse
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
    try:
        resp = client.chat.completions.create(**request)
    except Exception as e:
        return JSONResponse({"error": f"Model error: {e}"}, status_code=502)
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
        try:
            for chunk in client.chat.completions.create(**request):
                if chunk.usage:
                    usage = chunk.usage.model_dump()
                if chunk.choices and chunk.choices[0].delta.content:
                    yield f"data: {json.dumps({'delta': chunk.choices[0].delta.content})}\n\n"
        except Exception as e:
            # the model can die in the middle of a stream, so tell the page instead of just stopping
            yield f"data: {json.dumps({'error': f'Model error: {e}'})}\n\n"
            return
        yield f"data: {json.dumps({'done': True, 'request': request, 'usage': usage})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


app.mount("/", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static"), html=True))
