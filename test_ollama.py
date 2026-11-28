import ollama
import time
from datetime import datetime

start = time.perf_counter()

print("Starting inference...", flush=True)

response = ollama.chat(
    model="qwen3:1.7b",
    messages=[
        {
            "role": "system",
            "content": f"The current local date and time is {datetime.now()}."
        },
        {
            "role": "user",
            "content": "Say hello"
        }
    ],
    think=False,
    options={
        "num_ctx": 2048,
        "num_predict": 512
    }
)

print(response["message"]["content"])
print(f"Time: {time.perf_counter() - start:.2f} seconds")