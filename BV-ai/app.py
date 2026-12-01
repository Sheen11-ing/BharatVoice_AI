
import os
import json
import base64
from io import BytesIO

import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from gtts import gTTS

# ---------------- CONFIG ----------------

load_dotenv()

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide"
)

try:
    API_KEY = st.secrets.get("OPENAI_API_KEY", "")
except Exception:
    API_KEY = ""

API_KEY = API_KEY or os.getenv("OPENAI_API_KEY", "")
client = OpenAI(api_key=API_KEY) if API_KEY else None

# ---------------- LANGUAGES ----------------

LANGUAGES = {
    "Assamese": {"native": "অসমীয়া", "code": "as"},
    "Bengali": {"native": "বাংলা", "code": "bn"},
    "Bodo": {"native": "बड़ो", "code": "brx"},
    "Dogri": {"native": "डोगरी", "code": "doi"},
    "Gujarati": {"native": "ગુજરાતી", "code": "gu"},
    "Hindi": {"native": "हिन्दी", "code": "hi"},
    "Kannada": {"native": "ಕನ್ನಡ", "code": "kn"},
    "Kashmiri": {"native": "कॉशुर", "code": "ks"},
    "Konkani": {"native": "कोंकणी", "code": "kok"},
    "Maithili": {"native": "मैथिली", "code": "mai"},
    "Malayalam": {"native": "മലയാളം", "code": "ml"},
    "Manipuri": {"native": "মৈতৈলোন্", "code": "mni"},
    "Marathi": {"native": "मराठी", "code": "mr"},
    "Nepali": {"native": "नेपाली", "code": "ne"},
    "Odia": {"native": "ଓଡ଼ିଆ", "code": "or"},
    "Punjabi": {"native": "ਪੰਜਾਬੀ", "code": "pa"},
    "Sanskrit": {"native": "संस्कृतम्", "code": "sa"},
    "Santali": {"native": "ᱥᱟᱱᱛᱟᱲᱤ", "code": "sat"},
    "Sindhi": {"native": "سنڌي", "code": "sd"},
    "Tamil": {"native": "தமிழ்", "code": "ta"},
    "Telugu": {"native": "తెలుగు", "code": "te"},
    "Urdu": {"native": "اردو", "code": "ur"},
    "English": {"native": "English", "code": "en"}
}

# gTTS support is not available for every language.
TTS_CODES = {
    "Assamese": "as", "Bengali": "bn", "Gujarati": "gu",
    "Hindi": "hi", "Kannada": "kn", "Malayalam": "ml",
    "Marathi": "mr", "Nepali": "ne", "Odia": "or",
    "Punjabi": "pa", "Sanskrit": "sa", "Sindhi": "sd",
    "Tamil": "ta", "Telugu": "te", "Urdu": "ur",
    "English": "en"
}

# ---------------- UI TRANSLATION ----------------

UI_TEXT = {
    "tagline": "From Voice to Vision to Understanding",
    "intro": "Helping patients communicate their health concerns in their preferred language.",
    "patient": "Patient Information",
    "name": "Patient Name",
    "age": "Age",
    "interface": "Choose App Interface Language",
    "input_language": "Choose Your Speaking Language",
    "voice_title": "Patient Voice Intake",
    "voice_help": "Speak naturally in your preferred language.",
    "record": "Record your symptoms",
    "transcribe": "Convert Speech to Text",
    "typed_title": "Or Type Your Symptoms",
    "typed_label": "Enter your symptoms",
    "submit": "Submit Patient Information",
    "transcript": "Review Your Transcript",
    "confirm": "Confirm Transcript",
    "translate": "Translate for Doctor (English)",
    "translation": "Doctor's English Translation",
    "camera": "Camera Text Translation",
    "camera_help": "Take a picture of a document or text to translate it.",
    "capture": "Capture Image",
    "extract": "Extract and Translate Image Text",
    "speak": "Listen to Translation",
    "footer": "BharatVoice AI | Accessible multilingual healthcare communication",
    "disclaimer": "Demo only. Not a diagnostic or prescribing tool. Doctor verification is required."
}

@st.cache_data(show_spinner=False)
def translate_interface(language, api_key):
    if language == "English":
        return UI_TEXT

    if not api_key:
        return UI_TEXT

    try:
        ai = OpenAI(api_key=api_key)

        prompt = f"""
Translate every value in this JSON into {language}.
Use natural, simple language that ordinary patients can understand.
Keep all JSON keys unchanged.
Return valid JSON only.

{json.dumps(UI_TEXT, ensure_ascii=False)}
"""
        response = ai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0
        )

        translated = json.loads(response.choices[0].message.content)

        return {
            key: translated.get(key, value)
            for key, value in UI_TEXT.items()
        }

    except Exception:
        return UI_TEXT


# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: #fffdf5;
    color: #222222;
}
h1, h2, h3 {
    color: #242424;
}
.stButton > button {
    background: #f5c518;
    color: #171717;
    border-radius: 10px;
    border: none;
    font-weight: 700;
    min-height: 44px;
}
.stButton > button:hover {
    background: #e4b400;
    color: #111111;
}
div[data-testid="stMetric"] {
    background: #fff4c4;
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------

defaults = {
    "transcript": "",
    "english": "",
    "confirmed": False,
    "image_text": "",
    "image_translation": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- LANGUAGE SELECTORS ----------------

st.title("🇮🇳 BharatVoice AI")
st.caption("From Voice to Vision to Understanding")

interface_language = st.selectbox(
    "🌐 Choose App Interface Language",
    list(LANGUAGES.keys()),
    index=0
)

T = translate_interface(interface_language, API_KEY)

patient_language = st.selectbox(
    "🗣️ " + T["input_language"],
    list(LANGUAGES.keys()),
    index=4
)

st.success("● " + T["tagline"])

st.write(T["intro"])

st.divider()

# ---------------- PATIENT INFORMATION ----------------

st.header("👤 " + T["patient"])

col1, col2 = st.columns(2)

with col1:
    patient_name = st.text_input(T["name"])

with col2:
    age = st.number_input(
        T["age"],
        min_value=0,
        max_value=120,
        value=18
    )

st.divider()

# ---------------- VOICE INPUT ----------------

st.header("🎙️ " + T["voice_title"])
st.write(T["voice_help"])

audio = st.audio_input(T["record"])

if audio is not None:
    if st.button(T["transcribe"], use_container_width=True):

        if not client:
            st.error("OpenAI API key is missing. Configure OPENAI_API_KEY.")
        else:
            try:
                with st.spinner("Transcribing your voice..."):

                    result = client.audio.transcriptions.create(
                        model="whisper-1",
                        file=(
                            "patient_audio.wav",
                            audio.getvalue(),
                            "audio/wav"
                        ),
                        prompt=(
                            f"The patient is speaking in {patient_language}. "
                            "Preserve the original words and medical terms. "
                            "Do not translate or summarize."
                        )
                    )

                    st.session_state.transcript = result.text.strip()
                    st.session_state.english = ""
                    st.session_state.confirmed = False

                    st.success("Speech converted. Please review it below.")

            except Exception as e:
                st.error(f"Voice transcription error: {e}")

# ---------------- TYPED INPUT ----------------

st.subheader("⌨️ " + T["typed_title"])

typed_text = st.text_area(
    T["typed_label"],
    placeholder="Type here..."
)

if st.button(T["submit"], use_container_width=True):
    if typed_text.strip():
        st.session_state.transcript = typed_text.strip()
        st.session_state.english = ""
        st.session_state.confirmed = False
        st.success("Information captured.")
    else:
        st.warning("Please enter your symptoms first.")

# ---------------- TRANSCRIPT REVIEW ----------------

if st.session_state.transcript:

    st.divider()
    st.subheader("📝 " + T["transcript"])

    edited_transcript = st.text_area(
        "Check and correct the transcript before continuing.",
        value=st.session_state.transcript,
        key="transcript_review"
    )

    if st.button(T["confirm"], use_container_width=True):
        if edited_transcript.strip():
            st.session_state.transcript = edited_transcript.strip()
            st.session_state.confirmed = True
            st.session_state.english = ""
            st.success("Transcript confirmed.")
        else:
            st.warning("Transcript cannot be empty.")

    if st.session_state.confirmed:

        if st.button(T["translate"], use_container_width=True):

            if not client:
                st.error("OpenAI API key is missing.")
            else:
                try:
                    with st.spinner("Translating patient information..."):

                        response = client.chat.completions.create(
                            model="gpt-4o-mini",
                            messages=[
                                {
                                    "role": "system",
                                    "content": (
                                        "You are a careful healthcare "
                                        "translation assistant. Translate "
                                        "the patient's message into accurate "
                                        "natural English. Preserve the exact "
                                        "meaning. Do not diagnose, prescribe, "
                                        "or add medical facts. Mark unclear "
                                        "phrases as unclear. Return only "
                                        "the translation."
                                    )
                                },
                                {
                                    "role": "user",
                                    "content": (
                                        f"Original language: {patient_language}\n"
                                        f"Patient message: "
                                        f"{st.session_state.transcript}"
                                    )
                                }
                            ],
                            temperature=0
                        )

                        st.session_state.english = (
                            response.choices[0].message.content or ""
                        ).strip()

                except Exception as e:
                    st.error(f"Translation error: {e}")

# ---------------- ENGLISH OUTPUT ----------------

if st.session_state.english:

    st.divider()
    st.subheader("🌐 " + T["translation"])

    st.success(st.session_state.english)

    st.caption(
        "Patient-reported information only. "
        "This is not a medical diagnosis."
    )

    if st.button("🔊 " + T["speak"]):
        try:
            if patient_language not in TTS_CODES:
                st.warning(
                    "Speech playback is not currently configured "
                    "for this language."
                )
            else:
                speech = gTTS(
                    text=st.session_state.english,
                    lang="en"
                )
                audio_buffer = BytesIO()
                speech.write_to_fp(audio_buffer)
                st.audio(audio_buffer.getvalue(), format="audio/mp3")

        except Exception as e:
            st.error(f"Audio playback error: {e}")

# ---------------- CAMERA TRANSLATION ----------------

st.divider()
st.header("📷 " + T["camera"])
st.write(T["camera_help"])

camera_image = st.camera_input(T["capture"])

if camera_image is not None:

    st.image(camera_image, caption="Captured image", use_container_width=True)

    if st.button(T["extract"], use_container_width=True):

        if not client:
            st.error("OpenAI API key is missing.")
        else:
            try:
                with st.spinner("Reading and translating image text..."):

                    image_bytes = camera_image.getvalue()
                    encoded = base64.b64encode(image_bytes).decode("utf-8")

                    image_response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text",
                                        "text": (
                                            f"Read all visible text in this image. "
                                            f"Translate it into {patient_language}. "
                                            "Preserve the meaning. If text is "
                                            "unclear, mark it as unclear. "
                                            "Do not invent missing words."
                                        )
                                    },
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": (
                                                "data:image/jpeg;base64,"
                                                + encoded
                                            )
                                        }
                                    }
                                ]
                            }
                        ],
                        temperature=0
                    )

                    st.session_state.image_translation = (
                        image_response.choices[0].message.content or ""
                    ).strip()

            except Exception as e:
                st.error(f"Image translation error: {e}")

if st.session_state.image_translation:
    st.subheader("📄 Image Translation")
    st.info(st.session_state.image_translation)

# ---------------- FOOTER ----------------

st.divider()

st.caption(T["footer"])
st.caption(T["disclaimer"])
