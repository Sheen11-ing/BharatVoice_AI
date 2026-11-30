
import streamlit as st
from openai import OpenAI

st.divider()
st.subheader("🎙️ Patient Voice Assistant")

language = st.selectbox(
    "Select your language",
    ["Gujarati", "Hindi", "English"]
)

st.write("Speak your health concern below.")

audio = st.audio_input("Start Recording")

if audio:
    st.audio(audio)

    if st.button("Convert Speech to Text"):
        try:
            client = OpenAI(
                api_key=st.secrets["OPENAI_API_KEY"]
            )

            with st.spinner("Listening and converting..."):
                result = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=("patient_audio.wav", audio, "audio/wav"),
                    language={
                        "Gujarati": "gu",
                        "Hindi": "hi",
                        "English": "en"
                    }[language]
                )

            transcript = result.text

            st.success("Speech converted successfully!")

            corrected_text = st.text_area(
                "Review and edit your transcript",
                value=transcript,
                height=150,
                key="patient_transcript"
            )

            if st.button("Confirm Patient Message"):
                st.session_state["confirmed_message"] = corrected_text
                st.success("Patient message confirmed!")

        except Exception as e:
            st.error(f"Transcription failed: {e}")

import streamlit as st

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #fffdf5;
}
h1, h2, h3 {
    color: #b8860b;
}
.stButton > button {
    background-color: #f5c542;
    color: black;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)

st.title("🇮🇳 BharatVoice AI")
st.subheader("Breaking Language Barriers in Healthcare")

st.write(
    "A multilingual, voice-first healthcare "
    "communication assistant."
)

st.divider()

st.header("Patient Communication")

language = st.selectbox(
    "Select your language",
    ["Gujarati", "Hindi", "English"],
    key="patient_voice_language"

)

st.write("Selected language:", language)

patient_message = st.text_area(
    "Describe your health concern"
)

if st.button("Submit Patient Information"):
    if patient_message.strip():
        st.success("Patient information captured successfully.")
        st.write("Language:", language)
        st.write("Patient-reported concern:", patient_message)
        st.info("This information requires doctor verification.")
    else:
        st.warning("Please enter your concern first.")

st.divider()

st.caption(
    "BharatVoice AI | Healthcare communication, "
    "not medical diagnosis or prescription."
)
