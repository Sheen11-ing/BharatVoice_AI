
import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator
from dotenv import load_dotenv
import os

load_dotenv()

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background-color: #008080;
}
h1, h2, h3 {
    color: #303030;
}
.stButton>button {
    background-color: #f5c518;
    color: #222;
    border-radius: 12px;
    border: none;
    font-weight: bold;
    min-height: 45px;
}
.stButton>button:hover {
    background-color: #e6b400;
    color: black;
}
.card {
    background: #fff5cc;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #f3d66b;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION ----------
if "transcript" not in st.session_state:
    st.session_state.transcript = ""
if "english" not in st.session_state:
    st.session_state.english = ""

# ---------- HEADER ----------
st.title("BharatVoice AI")
st.caption("From Voice to Vision to Understanding")
st.success("● Communication Assistant | Patient Portal")

st.divider()

# ---------- PATIENT DETAILS ----------
st.header("👤 Patient Information")

c1, c2 = st.columns(2)

with c1:
    patient_name = st.text_input("Patient Name")

with c2:
    age = st.number_input("Age", min_value=0, max_value=120, value=18)

languages = {
    "Gujarati": "gu",
    "Hindi": "hi",
    "English": "en"
}

language = st.selectbox(
    "🗣️ Choose your preferred language",
    list(languages.keys())
)

st.divider()

# ---------- VOICE INTAKE ----------
st.header("🎙️ Patient Voice Intake")

st.write(
    "Speak naturally in your language. "
    "You can also type if recording is unavailable."
)

audio = st.audio_input("🎤 Record your symptoms")

if audio is not None:
    if st.button("Convert Speech to Text"):
        recognizer = sr.Recognizer()

        try:
            with st.spinner("Understanding your voice..."):
                with sr.AudioFile(audio) as source:
                    sound = recognizer.record(source)

                code = languages[language]

                if code == "gu":
                    transcript = recognizer.recognize_google(
                        sound, language="gu-IN"
                    )
                elif code == "hi":
                    transcript = recognizer.recognize_google(
                        sound, language="hi-IN"
                    )
                else:
                    transcript = recognizer.recognize_google(
                        sound, language="en-IN"
                    )

                st.session_state.transcript = transcript

        except sr.UnknownValueError:
            st.error("Speech unclear. Please repeat slowly.")
        except Exception as e:
            st.error(f"Audio error: {e}")

# ---------- TYPING FALLBACK ----------
typed_text = st.text_area(
    "Or type your symptoms here",
    placeholder="Example: Mara pet ma dukhhe che, be divas thi..."
)

if st.button("Submit Patient Information"):
    if typed_text.strip():
        st.session_state.transcript = typed_text.strip()
    if not st.session_state.transcript:
        st.warning("Please record or type your symptoms.")
    else:
        st.success("Patient information captured!")


# ---------- TRANSCRIPT ----------
if st.session_state.transcript:
    st.subheader("📝 Original Patient Transcript")
    st.info(st.session_state.transcript)

    
if st.button("Translate to English"):
    text_to_translate = st.session_state.transcript.strip()

    try:
        if language == "English":
            st.session_state.english = text_to_translate
        else:
            with st.spinner("Translating..."):
                translator = GoogleTranslator(
                    source="auto",
                    target="en"
                )
                result = translator.translate(text_to_translate)

                if result:
                    st.session_state.english = result
                else:
                    st.error("Translation returned empty text.")

    except Exception as e:
        st.error("Translation service is temporarily unavailable.")
        st.info("Please try again after a few minutes, or use the English text field as a temporary fallback.")

if st.session_state.english:
    st.subheader("🌐 English Translation")
    st.success(st.session_state.english)
