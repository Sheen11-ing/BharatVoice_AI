
import streamlit as st
import speech_recognition as sr
from deep_translator import GoogleTranslator, MyMemoryTranslator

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
.stButton > button {
    background-color: #f5c518;
    color: #222;
    border-radius: 12px;
    border: none;
    font-weight: bold;
    min-height: 45px;
}
.stButton > button:hover {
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
    "Breaking language barriers in healthcare "
    "through accessible voice-first communication."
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
    "Gujarati": {"code": "gu", "speech": "gu-IN"},
    "Hindi": {"code": "hi", "speech": "hi-IN"},
    "English": {"code": "en", "speech": "en-IN"}
}

language = st.selectbox(
    "🗣️ Select Preferred Language",
    list(languages.keys())
)

st.divider()

# ---------------- VOICE INTAKE ----------------

st.header("🎙️ Patient Voice Intake")

st.write("Speak naturally or type your symptoms below.")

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
                    language=languages[language]["speech"]
                )

                st.session_state.transcript = transcript
                st.session_state.english = ""

                st.success("Speech converted successfully!")

        except sr.UnknownValueError:
            st.error("Speech unclear. Please repeat slowly.")

        except Exception as e:
            st.error(f"Voice recognition error: {e}")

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

# ---------------- TRANSCRIPT ----------------

if st.session_state.transcript:

    st.divider()

    st.subheader("📝 Original Patient Transcript")
    st.info(st.session_state.transcript)

    # ---------------- TRANSLATION ----------------

    if st.button("🌐 Translate to English"):

        text = st.session_state.transcript.strip()

        if language == "English":
            st.session_state.english = text

        else:

            source_code = languages[language]["code"]

            try:
                with st.spinner("Translating your message..."):

                    result = None

                    # First translation service
                    try:
                        result = GoogleTranslator(
                            source=source_code,
                            target="en"
                        ).translate(text)
                    except Exception:
                        pass

                    # Backup translation service
                    if not result:
                        try:
                            result = MyMemoryTranslator(
                                source=source_code,
                                target="en"
                            ).translate(text)
                        except Exception:
                            pass

                    if result:
                        st.session_state.english = result
                        st.success("Translation completed!")

                    else:
                        st.error(
                            "Translation services are unavailable. "
                            "Please try again later or enter English text."
                        )

            except Exception:
                st.error("Translation temporarily unavailable.")

# ---------------- ENGLISH OUTPUT ----------------

if st.session_state.english:

    st.divider()

    st.subheader("🌐 English Translation")
    st.success(st.session_state.english)

    st.caption(
        "Patient-reported information translated into English. "
        "Doctor verification is required."
    )

# ---------------- DOCTOR REVIEW ----------------

st.divider()

st.header("👨‍⚕️ Doctor Review")

st.info(
    "Translated information should be reviewed and confirmed "
    "by a qualified healthcare professional."
)

if st.session_state.english:

    if st.button("Confirm Doctor Review"):
        st.success("Demo review confirmation recorded in this session.")

# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "🇮🇳 BharatVoice AI | Accessible Multilingual Healthcare Communication"
)

st.caption(
    "Hackathon prototype only. No diagnosis or prescriptions."
)

