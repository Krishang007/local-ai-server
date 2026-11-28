import streamlit as st
import httpx

API_URL = "http://127.0.0.1:8000/api/chat/stream"

st.set_page_config(
    page_title="Local AI",
    page_icon="🤖"
)

st.title("Local AI Assistant")
st.caption("Powered by Qwen3 on Raspberry Pi")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.sidebar.button("New Chat"):
    st.session_state.messages = []
    st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


def generate_response(prompt):
    with httpx.stream(
        "POST",
        API_URL,
        json={"message": prompt},
        timeout=180.0
    ) as response:
        response.raise_for_status()

        for chunk in response.iter_text():
            yield chunk


if prompt := st.chat_input("Ask me anything..."):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            reply = st.write_stream(
                generate_response(prompt)
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": reply
            })

        except httpx.HTTPError as exc:
            st.error(f"Server error: {exc}")