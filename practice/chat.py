import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
import streamlit as st

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

api_key = os.getenv("GEMINI_APIKEY")
client = genai.Client(api_key=api_key) if api_key else None

conversations = []


def chat(user_message, history=None):
    if client is None:
        raise RuntimeError(
            "GEMINI_APIKEY is not set in the environment or project .env file."
        )

    active_history = conversations if history is None else history
    pending_history = active_history + [
        {"role": "user", "parts": [{"text": user_message}]}
    ]

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=pending_history,
    )
    reply = response.text
    if not reply:
        raise RuntimeError("Gemini returned an empty response.")

    active_history.extend(
        [
            {"role": "user", "parts": [{"text": user_message}]},
            {"role": "model", "parts": [{"text": reply}]},
        ]
    )
    return reply


st.set_page_config(page_title="Gemini Chat")
st.title("Gemini Chat")
st.caption("Chat with Gemini. Your conversation stays in this browser session.")

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []
if "conversation_history" not in st.session_state:
    st.session_state.conversation_history = []

with st.sidebar:
    st.subheader("Conversation")
    if client is None:
        st.warning("Set GEMINI_APIKEY in your environment or project .env file.")
    if st.button("Clear chat", use_container_width=True):
        st.session_state.chat_messages = []
        st.session_state.conversation_history = []
        st.rerun()

for message in st.session_state.chat_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_message = st.chat_input("Type your message")
if user_message:
    st.session_state.chat_messages.append(
        {"role": "user", "content": user_message}
    )
    with st.chat_message("user"):
        st.markdown(user_message)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Gemini is thinking..."):
                reply = chat(user_message, st.session_state.conversation_history)
            st.markdown(reply)
        st.session_state.chat_messages.append(
            {"role": "assistant", "content": reply}
        )
    except Exception as error:
        st.error(f"Could not get a reply from Gemini: {error}")
