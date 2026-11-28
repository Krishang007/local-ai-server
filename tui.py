import httpx
from textual import on
from textual.app import App, ComposeResult
from textual.widgets import Footer, Header, Input, RichLog


class ChatTUI(App):
    TITLE = "Local AI Chat"

    def compose(self) -> ComposeResult:
        yield Header()
        yield RichLog(id="transcript", markup=False)
        yield Input(placeholder="Type a message and press Enter")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one(Input).focus()
        self.query_one(RichLog).write("Connected to the local AI chat API.")

    @on(Input.Submitted)
    async def send_message(self, event: Input.Submitted) -> None:
        message = event.value.strip()
        if not message:
            return

        event.input.value = ""
        event.input.disabled = True
        transcript = self.query_one(RichLog)
        transcript.write(f"You: {message}")

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    "http://127.0.0.1:8000/api/chat",
                    json={"message": message},
                )
                response.raise_for_status()
                reply = response.json()["response"]

            transcript.write(f"Assistant: {reply}")
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            transcript.write(f"Request failed: {exc}")
        finally:
            event.input.disabled = False
            event.input.focus()


if __name__ == "__main__":
    ChatTUI().run()