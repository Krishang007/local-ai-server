from fastapi import FastAPI
from pydantic import BaseModel
import ollama
from datetime import datetime

app = FastAPI()


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def root():
    return {
        "name": "Raspberry Pi Local AI Server",
        "status": "online",
        "model": "qwen3:1.7b"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    now = datetime.now()

    response = ollama.chat(
        model="qwen3:1.7b",
        messages=[
            {
                "role": "system",
                "content": f"The current local date and time is {now}."
            },
            {
                "role": "user",
                "content": request.message
            }
        ]
    )

    return {
        "response": response["message"]["content"]
    }

