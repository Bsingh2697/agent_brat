import os
import tempfile
from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from agent import chat as agent_chat
from transcribe import transcribe

app = FastAPI()

_history: list[dict] = []


@app.post("/api/transcribe")
async def api_transcribe(audio: UploadFile = File(...)):
    suffix = ".webm" if "webm" in (audio.content_type or "") else ".wav"
    data = await audio.read()
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(data)
        tmp_path = tmp.name
    try:
        text = transcribe(tmp_path)
    finally:
        os.unlink(tmp_path)
    return {"text": text}


class ChatRequest(BaseModel):
    message: str


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    global _history
    reply, _history = agent_chat(_history, req.message)
    return {"reply": reply}


@app.post("/api/reset")
async def api_reset():
    global _history
    _history = []
    return {"ok": True}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
