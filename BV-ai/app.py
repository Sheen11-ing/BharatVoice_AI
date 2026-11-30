
import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #fffdf5;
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

st.write(
    "Helping patients communicate their health concerns "
    "in their preferred language."
)

st.divider()

# ---------------- PATIENT DETAILS ----------------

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
    "Gujarati": "gu",
    "Hindi": "hi",
    "English": "en"
}

language = st.selectbox(
    "🗣️ Choose your preferred language",
    list(languages.keys())
)

st.divider()

# ---------------- VOICE INPUT ----------------

st.header("🎙️ Patient Voice Intake")

st.write("Speak naturally or type your symptoms.")

audio = st.audio_input("🎤 Record your symptoms")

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
                    language={
                        "Gujarati": "gu-IN",
                        "Hindi": "hi-IN",
                        "English": "en-IN"
                    }[language]
                )

                st.session_state.transcript = transcript
                st.session_state.english = ""

                st.success("Speech converted successfully!")

        except sr.UnknownValueError:
            st.error("Speech unclear. Please repeat slowly.")

        except Exception as e:
            st.error(f"Audio error: {e}")

# ---------------- TEXT INPUT ----------------

typed_text = st.text_area(
    "⌨️ Or type your symptoms",
    placeholder="Enter your symptoms here..."
)

if st.button("Submit Patient Information"):

    if typed_text.strip():
        st.session_state.transcript = typed_text.strip()
        st.session_state.english = ""
        st.success("Patient information captured!")

    elif not st.session_state.transcript:
        st.warning("Please record or type your symptoms.")

# ---------------- ORIGINAL TEXT ----------------

if st.session_state.transcript:

    st.subheader("📝 Original Patient Transcript")
    st.info(st.session_state.transcript)

    # ---------------- FREE TRANSLATION ----------------

    if st.button("🌐 Translate to English"):

        if language == "English":
            st.session_state.english = st.session_state.transcript

        else:
            try:
                with st.spinner("Translating..."):

                    translator = GoogleTranslator(
                        source="auto",
                        target="en"
                    )

                    result = translator.translate(
                        st.session_state.transcript
                    )

                    if result:
                        st.session_state.english = result
                        st.success("Translation completed!")

                    else:
                        st.error("Translation returned empty text.")

            except Exception:
                st.error(
                    "Translation service is temporarily unavailable. "
                    "Please try again or use the English input."
                )

# ---------------- TRANSLATED OUTPUT ----------------

if st.session_state.english:

    st.subheader("🌐 English Translation")
    st.success(st.session_state.english)

    st.caption(
        "Translation of patient-reported information. "
        "Doctor verification is required."
    )

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "BharatVoice AI | Accessible Healthcare Communication 🇮🇳"
)

st.caption(
    "Demo only. Not a diagnostic or prescription tool."
)
