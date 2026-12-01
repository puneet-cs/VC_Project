"""Streamlit Cloud version of the Groq voice assistant (text chat)."""

import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

st.set_page_config(page_title="Voice Assistant", layout="wide")

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    try:
        GROQ_API_KEY = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        pass

if not GROQ_API_KEY:
    st.error("Missing GROQ_API_KEY. Add it in Streamlit Cloud app Settings → Secrets.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)
MODEL = "llama-3.3-70b-versatile"


def get_ai_response(messages):
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
        )
        result = response.choices[0].message.content
        return result.strip() if result else "Sorry, I couldn't generate a response."
    except Exception as e:
        return f"Error getting AI response: {e}"


def main():
    st.title("Baby SIRI Voice Assistant")
    st.caption("Cloud deployment uses text chat. Microphone and speaker access are unavailable on the server.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {"role": "system", "content": "You are a helpful voice assistant. Reply just one line"}
        ]
    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.sidebar:
        st.header("Controls")
        user_text = st.text_input("Type your message:", key="text_input")
        if st.button("Send", use_container_width=True) and user_text:
            st.session_state.messages.append({"role": "user", "content": user_text})
            st.session_state.chat_history.append({"role": "user", "content": user_text})
            with st.spinner("Thinking..."):
                ai_response = get_ai_response(st.session_state.chat_history)
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            st.session_state.chat_history.append({"role": "assistant", "content": ai_response})
            st.rerun()

        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.chat_history = [
                {"role": "system", "content": "You are a helpful voice assistant. Reply just one line"}
            ]
            st.rerun()

    st.subheader("Conversation")
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if not st.session_state.messages:
        st.info("Welcome! Type a message in the sidebar to start chatting.")

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:#666;'><p>Powered by Groq AI • Built with Streamlit • Copyright: Puneet Kansal</p></div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
