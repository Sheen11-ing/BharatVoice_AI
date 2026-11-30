
import streamlit as st
from openai import OpenAI
import base64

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
    color: #a87900;
}
.stButton > button {
    background-color: #f5c542;
    color: black;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# ---------------- API CLIENT ----------------
def get_client():
    try:
        return OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
    except Exception:
        st.error("API key missing. Add OPENAI_API_KEY in Streamlit Secrets.")
        return None


# ---------------- HEADER ----------------
st.title("🇮🇳 BharatVoice AI")
st.subheader("Breaking Language Barriers in Healthcare")

st.write(
    "A multilingual, voice-first healthcare "
    "communication assistant for India."
)

st.info(
    "Communicate with healthcare providers in your "
    "preferred language. All medical information "
    "requires doctor verification."
)

st.divider()


# =================================================
# 1. PATIENT VOICE INPUT
# =================================================

st.header("🎙️ Patient Voice Assistant")

language = st.selectbox(
    "Select your speaking language",
    ["Gujarati", "Hindi", "English"],
    key="voice_language"
)

language_codes = {
    "Gujarati": "gu",
    "Hindi": "hi",
    "English": "en"
}

st.write("Speak your health concern below.")

audio = st.audio_input("🎤 Start Recording")

if audio:
    st.audio(audio)

    if st.button("Convert Speech to Text", key="convert_voice"):

        client = get_client()

        if client:
            try:
                with st.spinner("Converting your speech..."):

                    result = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=(
                            "patient_audio.wav",
                            audio.getvalue(),
                            audio.type or "audio/wav"
                        ),
                        language=language_codes[language]
                    )

                st.session_state["edited_transcript"] = result.text
                st.success("Speech converted successfully!")

            except Exception as e:
                st.error(f"Transcription error: {e}")


# ---------------- TRANSCRIPT REVIEW ----------------

if "edited_transcript" not in st.session_state:
    st.session_state["edited_transcript"] = ""

transcript = st.text_area(
    "Review and correct your patient message",
    key="edited_transcript",
    height=120
)

if st.button("Confirm Patient Message", key="confirm_voice"):

    if transcript.strip():
        st.session_state["confirmed_message"] = transcript
        st.success("Patient message confirmed!")
    else:
        st.warning("Please record or enter a message first.")


# =================================================
# 2. TRANSLATION
# =================================================

st.divider()
st.header("🌐 Language Translation")

target_language = st.selectbox(
    "Translate patient message into",
    ["English", "Hindi", "Gujarati"],
    key="translation_language"
)

if st.button("Translate Message", key="translate_message"):

    message = st.session_state.get("confirmed_message", "")
    client = get_client()

    if not message:
        st.warning("Confirm a patient message first.")

    elif client:
        try:
            with st.spinner("Translating..."):

                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "Translate the patient's message accurately "
                                "into the requested language. Preserve medical "
                                "terms, numbers, symptoms, medicines and meaning. "
                                "Do not add medical advice or facts."
                            )
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Translate into {target_language}: {message}"
                            )
                        }
                    ]
                )

            st.session_state["translated_message"] = (
                response.choices[0].message.content
            )

        except Exception as e:
            st.error(f"Translation error: {e}")


if st.session_state.get("translated_message"):
    st.subheader("Translated Message")
    st.write(st.session_state["translated_message"])


# =================================================
# 3. TEXT TO SPEECH
# =================================================

st.divider()
st.header("🔊 Voice Playback")

if st.button("Read Translated Message", key="speak_translation"):

    text_to_speak = st.session_state.get("translated_message", "")
    client = get_client()

    if not text_to_speak:
        st.warning("Translate a message first.")

    elif client:
        try:
            with st.spinner("Generating voice..."):

                speech = client.audio.speech.create(
                    model="tts-1",
                    voice="alloy",
                    input=text_to_speak
                )

                st.audio(speech.content, format="audio/mp3")

        except Exception as e:
            st.error(f"Voice generation error: {e}")


# =================================================
# 4. CAMERA OCR TRANSLATION
# =================================================

st.divider()
st.header("📷 Camera-Based Document Translation")

st.write(
    "Capture a prescription, medical instruction "
    "or healthcare document."
)

image_file = st.camera_input("Open Camera")

if image_file:

    st.image(image_file, caption="Captured Document")

    ocr_language = st.selectbox(
        "Translate document into",
        ["English", "Hindi", "Gujarati"],
        key="ocr_language"
    )

    if st.button("Read and Translate Document"):

        client = get_client()

        if client:
            try:
                image_data = base64.b64encode(
                    image_file.getvalue()
                ).decode("utf-8")

                with st.spinner("Reading and translating document..."):

                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text",
                                        "text": (
                                            f"Read the visible text in this "
                                            f"medical document and translate "
                                            f"it into {ocr_language}. Preserve "
                                            "medicine names, numbers and dosage "
                                            "exactly. Mark unclear text as "
                                            "'Unclear'. Never guess missing "
                                            "medical information."
                                        )
                                    },
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": (
                                                "data:image/jpeg;base64,"
                                                + image_data
                                            )
                                        }
                                    }
                                ]
                            }
                        ]
                    )

                st.subheader("Document Translation")
                st.write(response.choices[0].message.content)

            except Exception as e:
                st.error(f"Document reading error: {e}")


# =================================================
# 5. DOCTOR DASHBOARD
# =================================================

st.divider()
st.header("🩺 Doctor Dashboard")

confirmed = st.session_state.get("confirmed_message", "")

if confirmed:

    st.subheader("Patient-Reported Information")
    st.write(confirmed)

    if st.button("Generate Doctor Summary"):

        client = get_client()

        if client:
            try:
                with st.spinner("Preparing patient summary..."):

                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "Create a concise doctor-verifiable "
                                    "summary using only facts explicitly "
                                    "reported by the patient. Organize the "
                                    "reported symptoms, duration and other "
                                    "details if present. Mark missing details "
                                    "as not provided. Do not diagnose, "
                                    "prescribe or infer medical facts."
                                )
                            },
                            {
                                "role": "user",
                                "content": confirmed
                            }
                        ]
                    )

                st.subheader("Patient Communication Summary")
                st.write(response.choices[0].message.content)
                st.info("For doctor review and verification only.")

            except Exception as e:
                st.error(f"Summary error: {e}")

else:
    st.info("Confirm a patient message to view it in the doctor dashboard.")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "BharatVoice AI | Healthcare communication, "
    "not medical diagnosis or prescription."
)
