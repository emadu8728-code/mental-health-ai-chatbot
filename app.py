import streamlit as st
from google import genai

st.set_page_config(
    page_title="Mental Health AI Chatbot",
    page_icon="🧠",
    layout="centered"
)

st.title("🧠 Mental Health AI Chatbot")
st.write("A supportive AI companion for mental health and student well-being.")

# Gemini API Key
api_key = st.secrets["GEMINI_API_KEY"]

# Create Gemini client
client = genai.Client(api_key=api_key)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
prompt = st.chat_input("Ask about mental health...")

if prompt:

    # Display user message
    with st.chat_message("user"):
        st.write(prompt)

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    try:
        system_prompt = f"""
You are a supportive Mental Health AI Assistant for students.

Help users with:
- Stress
- Anxiety
- Loneliness
- Breakups
- Study pressure
- Motivation
- Sleep
- Emotional well-being

Give friendly, supportive and simple responses.

Do not diagnose medical or mental health conditions.

If professional support may be helpful, encourage the user to speak
with a qualified mental health professional.

User message:
{prompt}
"""

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=system_prompt
        )

        reply = response.text

        # Display AI response
        with st.chat_message("assistant"):
            st.write(reply)

        # Save response
        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })

    except Exception as e:
        st.error("Unable to connect to the AI service.")
        st.write(e)