
import os
import streamlit as st
import speech_recognition as sr
from openai import OpenAI
from dotenv import load_dotenv

# ---------------- CONFIGURATION ----------------

load_dotenv()

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide"
)

# Read API key from Streamlit Cloud Secrets or local .env
try:
    API_KEY = st.secrets.get("OPENAI_API_KEY", "")
except Exception:
    API_KEY = ""

if not API_KEY:
    API_KEY = os.getenv("OPENAI_API_KEY", "")

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #fffdf5;
    color: #252525;
}

h1, h2, h3 {
    color: #252525;
}

.stButton > button {
    background-color: #f5c518;
    color: #222222;
    border-radius: 10px;
    border: none;
    font-weight: bold;
    min-height: 45px;
}

.stButton > button:hover {
    background-color: #e6b400;
    color: black;
}

div[data-testid="stMetric"] {
    background-color: #fff5cc;
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------

if "transcript" not in st.session_state:
    st.session_state.transcript = ""

if "english" not in st.session_state:
    st.session_state.english = ""

# ---------------- HEADER ----------------

st.title("🇮🇳 BharatVoice AI")
st.caption("From Voice to Vision to Understanding")

st.success("● Multilingual Healthcare Communication Assistant")

st.markdown("""
Helping patients communicate their health concerns
in their preferred language.
""")

st.divider()

# ---------------- PATIENT INFORMATION ----------------

st.header("👤 Patient Information")

col1, col2 = st.columns(2)

with col1:
    patient_name = st.text_input("Patient Name")

with col2:
    age = st.number_input(
        "Age",
        min_value=0,
        max_value=120,
        value=18
    )

languages = {
    "Gujarati": {"code": "gu", "speech": "gu-IN"},
    "Hindi": {"code": "hi", "speech": "hi-IN"},
    "English": {"code": "en", "speech": "en-IN"}
}

language = st.selectbox(
    "🗣️ Select your preferred language",
    list(languages.keys())
)

st.divider()

# ---------------- VOICE INTAKE ----------------

st.header("🎙️ Patient Voice Intake")

st.write(
    "Speak naturally in your preferred language. "
    "You can also type your symptoms."
)

audio = st.audio_input("Record your symptoms")

if audio is not None:
    if st.button("Convert Speech to Text"):

        recognizer = sr.Recognizer()

        try:
            with st.spinner("Understanding your voice..."):

                audio.seek(0)

                with sr.AudioFile(audio) as source:
                    sound = recognizer.record(source)

                transcript = recognizer.recognize_google(
                    sound,
                    language=languages[language]["speech"]
                )

                st.session_state.transcript = transcript
                st.session_state.english = ""

                st.success("Speech converted successfully!")

        except sr.UnknownValueError:
            st.error("Speech unclear. Please speak slowly and try again.")

        except sr.RequestError:
            st.error("Speech recognition service is unavailable. Try typing instead.")

        except Exception as e:
            st.error(f"Audio error: {e}")

# ---------------- TEXT INPUT ----------------

st.subheader("⌨️ Type Symptoms")

typed_text = st.text_area(
    "Enter your symptoms",
    placeholder="Example: My stomach has been hurting for two days..."
)

if st.button("Submit Patient Information"):

    if typed_text.strip():
        st.session_state.transcript = typed_text.strip()
        st.session_state.english = ""
        st.success("Patient information captured!")

    elif not st.session_state.transcript:
        st.warning("Please record or type your symptoms.")

# ---------------- ORIGINAL TRANSCRIPT ----------------

if st.session_state.transcript:

    st.divider()

    st.subheader("📝 Original Patient Transcript")

    st.info(st.session_state.transcript)

    # ---------------- OPENAI TRANSLATION ----------------

    if st.button("🌐 Translate to English"):

        if not API_KEY:
            st.error(
                "OpenAI API key is missing. "
                "Please configure OPENAI_API_KEY in Streamlit Secrets."
            )

        else:
            try:
                client = OpenAI(api_key=API_KEY)

                with st.spinner("Translating patient information..."):

                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are a careful healthcare language "
                                    "translation assistant. Translate the "
                                    "patient's message into accurate, natural "
                                    "English. Preserve the original medical "
                                    "meaning. Do not diagnose, prescribe, "
                                    "assume, or add medical facts. If a phrase "
                                    "is unclear, mark it as unclear rather "
                                    "than guessing. Return only the translation."
                                )
                            },
                            {
                                "role": "user",
                                "content": st.session_state.transcript
                            }
                        ],
                        temperature=0
                    )

                    translated_text = (
                        response.choices[0].message.content
                    )

                    if translated_text:
                        st.session_state.english = translated_text
                        st.success("Translation completed!")

                    else:
                        st.error("Translation returned empty text.")

            except Exception as e:
                st.error(f"Translation error: {e}")

# ---------------- TRANSLATED OUTPUT ----------------

if st.session_state.english:

    st.divider()

    st.subheader("🌐 English Translation")

    st.success(st.session_state.english)

    st.caption(
        "This is a translation of patient-reported information, "
        "not a medical diagnosis."
    )

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "BharatVoice AI | Built for accessible multilingual "
    "healthcare communication in India 🇮🇳"
)

st.caption(
    "Demo only. Do not use for clinical decisions. "
    "Doctor verification is required."
)
