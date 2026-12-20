import json
import os
import uuid

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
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
DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "assistants.json")

app = FastAPI(title="EASY-ASSISTANT")


def load_assistants():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE) as f:
        return json.load(f)


def save_assistants(assistants):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(assistants, f, indent=2, ensure_ascii=False)


@app.get("/api/assistants")
def list_assistants():
    return [
        {**a, "document": None, "document_chars": len(a["document"])}
        for a in load_assistants().values()
    ]


@app.post("/api/assistants")
async def create_assistant(
    name: str = Form(...),
    system_prompt: str = Form(...),
    template: str = Form(...),
    file: UploadFile = File(...),
):
    template = template.replace("\r\n", "\n")  # browsers send textarea line breaks as \r\n
    if "{context}" not in template or "{user_input}" not in template:
        raise HTTPException(400, "The template needs both {context} and {user_input}.")
    try:
        document = (await file.read()).decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(400, "Please upload a plain-text (.txt) file.")

    assistants = load_assistants()
    a = {
        "id": uuid.uuid4().hex[:8],
        "name": name,
        "system_prompt": system_prompt,
        "template": template,
        "filename": file.filename,
        "document": document,
    }
    assistants[a["id"]] = a
    save_assistants(assistants)
    return {**a, "document": None, "document_chars": len(document)}


@app.delete("/api/assistants/{assistant_id}")
def delete_assistant(assistant_id: str):
    assistants = load_assistants()
    assistants.pop(assistant_id, None)
    save_assistants(assistants)
    return {"ok": True}


class ChatRequest(BaseModel):
    assistant_id: str | None = None
    messages: list[dict]


def fill(template, document, content):
    # replace() and not format(): a document with { } in it would break format()
    if isinstance(content, str):
        return template.replace("{context}", document).replace("{user_input}", content)
    return [
        {**part, "text": fill(template, document, part["text"])} if part["type"] == "text" else part
        for part in content
    ]


def build_request(req: ChatRequest):
    if not req.assistant_id:
        system = "You are a helpful assistant."
        messages = req.messages
    else:
        a = load_assistants().get(req.assistant_id)
        if not a:
            raise HTTPException(404, "Assistant not found.")
        system = a["system_prompt"]
        # history stays bare; only the newest question gets the whole document, fresh every turn
        last = req.messages[-1]
        messages = req.messages[:-1] + [{**last, "content": fill(a["template"], a["document"], last["content"])}]
    return {"model": MODEL, "messages": [{"role": "system", "content": system}] + messages}


@app.post("/api/chat")
def chat(req: ChatRequest):
    request = build_request(req)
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
    request = {**build_request(req), "stream": True, "stream_options": {"include_usage": True}}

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
