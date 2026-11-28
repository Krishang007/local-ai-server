
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import ollama
from datetime import datetime

app = FastAPI()

MODEL = "qwen3:1.7b"

OPTIONS = {
    "num_ctx": 2048,
    "num_predict": -1,
    "temperature": 0.3,
    "num_thread": 4
}


class ChatRequest(BaseModel):
    message: str


def build_messages(message: str):
    return [
        {
            "role": "system",
            "content": (
                f"Current date and time: {datetime.now()}. "
                "Answer directly and concisely. "
                "Provide the final result first. "
                "Use Markdown and LaTeX for equations. "
                "Do not repeat the question."
            )
        },
        {
            "role": "user",
            "content": message
        }
    ]


@app.get("/")
def root():
    return {
        "name": "Raspberry Pi Local AI Server",
        "status": "online",
        "model": MODEL
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    response = ollama.chat(
        model=MODEL,
        messages=build_messages(request.message),
        think=False,
        keep_alive="30m",
        options=OPTIONS
    )

    return {
        "response": response["message"]["content"]
    }


@app.post("/api/chat/stream")
def chat_stream(request: ChatRequest):

    def generate():
        stream = ollama.chat(
            model=MODEL,
            messages=build_messages(request.message),
            stream=True,
            think=False,
            keep_alive="30m",
            options=OPTIONS
        )

        for chunk in stream:
            yield chunk["message"]["content"]

            if chunk.done:
                print("\n--- Inference Metrics ---")
                print("Stop reason:", chunk.done_reason)
                print("Generated tokens:", chunk.eval_count)

                if chunk.total_duration:
                    print(
                        f"Total latency: "
                        f"{chunk.total_duration / 1e9:.2f}s"
                    )

                if chunk.load_duration:
                    print(
                        f"Model loading: "
                        f"{chunk.load_duration / 1e9:.2f}s"
                    )

                if chunk.eval_duration and chunk.eval_count:
                    speed = chunk.eval_count / (
                        chunk.eval_duration / 1e9
                    )
                    print(f"Speed: {speed:.2f} tokens/s")

                print("-------------------------", flush=True)

    return StreamingResponse(
        generate(),
        media_type="text/plain"
    )
