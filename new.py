import time
import streamlit as st

st.title("Real-Time Chat")

# 1. Shared storage across all connected devices/tabs
@st.cache_resource
def get_message_store():
    return []

messages = get_message_store()

# 2. User identification
sender = st.text_input("Your name", value="User 1")

# 3. Auto-refreshing chat display (runs every 1 second)
@st.fragment(run_every="1s")
def display_messages():
    with st.container(height=350):
        for msg in messages:
            with st.chat_message(msg["role"]):
                st.write(f"**{msg['sender']}**: {msg['text']}")

display_messages()

# 4. Message input (stays outside the fragment so typing isn't interrupted)
if prompt := st.chat_input("Type a message..."):
    messages.append({
        "role": "user",
        "sender": sender,
        "text": prompt,
        "timestamp": time.time(),
    })
    st.rerun(scope="fragment")
