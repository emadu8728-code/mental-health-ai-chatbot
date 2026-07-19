import streamlit as st
from google import genai
from streamlit_mic_recorder import speech_to_text

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Mental Health AI",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM UI ----------------
st.markdown("""
<style>
    .stApp {
        max-width: 850px;
        margin: auto;
    }

    [data-testid="stChatMessage"] {
        border-radius: 18px;
        padding: 10px;
        margin-bottom: 10px;
    }

    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 0px;
    }

    .subtitle {
        text-align: center;
        opacity: 0.7;
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- API KEY ----------------
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("GEMINI_API_KEY is missing. Add it in Streamlit Secrets.")
    st.stop()

# ---------------- SESSION HISTORY ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">🧠 Mental Health AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your supportive AI companion 💙</div>',
    unsafe_allow_html=True
)

# ---------------- CONTROLS ----------------
col1, col2 = st.columns(2)

with col1:
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

with col2:
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------------- DISPLAY CHAT HISTORY ----------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ---------------- VOICE INPUT ----------------
st.markdown("#### 🎙️ Voice Input")

voice_text = speech_to_text(
    language="en",
    start_prompt="🎤 Tap to Speak",
    stop_prompt="⏹️ Stop Recording",
    just_once=True,
    use_container_width=True,
    key="voice_input"
)

# ---------------- TEXT INPUT ----------------
typed_prompt = st.chat_input(
    "Message Mental Health AI..."
)

# Voice OR typed input
prompt = typed_prompt or voice_text

# ---------------- PROCESS MESSAGE ----------------
if prompt:

    # Avoid processing same voice text repeatedly
    if voice_text:
        if st.session_state.get("last_voice_text") == voice_text:
            st.stop()

        st.session_state.last_voice_text = voice_text

    # User message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    try:

        # Include recent conversation context
        conversation = ""

        for msg in st.session_state.messages[-10:]:
            conversation += (
                f'{msg["role"]}: {msg["content"]}\n'
            )

        system_prompt = f"""
You are a supportive Mental Health AI Assistant primarily designed
for students and young adults.

You can provide supportive guidance about:

- Stress
- Anxiety
- Loneliness
- Breakups
- Study pressure
- Exam stress
- Motivation
- Sleep habits
- Emotional well-being
- Confidence
- Overthinking
- Friendship problems
- Academic pressure

Your communication style should be:
- Friendly
- Calm
- Supportive
- Simple and easy to understand
- Non-judgmental

Important safety instructions:

Do not diagnose medical or mental health conditions.

Do not claim to replace a psychologist, psychiatrist, doctor,
counsellor, or other qualified professional.

If the user appears to be in immediate danger or expresses an
intention to seriously harm themselves or someone else, encourage
them to contact local emergency services and seek immediate help
from a trusted person nearby.

Keep responses concise unless the user asks for more detail.

Here is the recent conversation:

{conversation}

Respond naturally to the user's latest message.
"""

        with st.spinner("Thinking..."):

            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=system_prompt
            )

            reply = response.text

        # Save AI response
        st.session_state.messages.append({
            "role": "assistant",
            "content": reply
        })

        # Display AI response
        with st.chat_message("assistant"):
            st.markdown(reply)

    except Exception as e:
        st.error("Unable to connect to the AI service.")
        st.error(str(e))