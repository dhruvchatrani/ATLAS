import streamlit as st
import requests
import time
import uuid

st.set_page_config(page_title="ATLAS AI", page_icon="", layout="wide")

API_URL = "http://localhost:8000"

st.title(" ATLAS: Autonomous Tool-Linked Agent System")
st.markdown("---")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "plan" not in st.session_state:
    st.session_state.plan = "No active plan."
if "scratchpad" not in st.session_state:
    st.session_state.scratchpad = "No active thoughts."
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

with st.sidebar:
    st.header(" Agent Brain State")
    st.caption(f"Session ID: {st.session_state.thread_id}")
    st.subheader(" Current Plan")
    st.info(st.session_state.plan)
    
    st.subheader(" Scratchpad / Thoughts")
    st.warning(st.session_state.scratchpad)
    
    if st.button("Clear History"):
        st.session_state.messages = []
        st.session_state.plan = "No active plan."
        st.session_state.scratchpad = "No active thoughts."
        st.session_state.thread_id = str(uuid.uuid4()) # Generate new ID to wipe backend memory
        st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask ATLAS anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.status("Thinking...", expanded=True) as status:
            try:
                response = requests.post(
                    f"{API_URL}/chat", 
                    json={"message": prompt, "thread_id": st.session_state.thread_id}
                )
                if response.status_code == 200:
                    data = response.json()
                    ai_response = data["response"]
                    st.session_state.plan = data["plan"]
                    st.session_state.scratchpad = data["scratchpad"]
                    
                    st.markdown(ai_response)
                    st.session_state.messages.append({"role": "assistant", "content": ai_response})
                    status.update(label="Ready", state="complete", expanded=False)
                else:
                    st.error(f"Error: {response.status_code} - {response.text}")
                    status.update(label="Error", state="error")
            except Exception as e:
                st.error(f"Failed to connect to backend: {e}")
                status.update(label="Failed", state="error")
