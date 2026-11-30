
import streamlit as st
import io
from datetime import datetime

# Optional translation library
try:
    from deep_translator import GoogleTranslator, MyMemoryTranslator
    TRANSLATION_AVAILABLE = True
except ImportError:
    TRANSLATION_AVAILABLE = False

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- THEME ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #07110f;
    --panel: #101d1a;
    --teal: #20d6b0;
    --teal2: #0ca889;
    --white: #f4fffc;
    --muted: #a5bbb4;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg);
    color: var(--white);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(7,17,15,0.9);
}

[data-testid="stSidebar"] {
    background: #0b1915;
    border-right: 1px solid #1c3930;
}

h1, h2, h3, h4 {
    color: var(--white) !important;
    font-family: 'Space Grotesk', sans-serif !important;
}

p, label, span, li, div {
    color: inherit;
}

.hero {
    background: linear-gradient(120deg, #102a23 0%, #0b1916 60%, #123b30 100%);
    border: 1px solid #245344;
    border-radius: 24px;
    padding: 38px 34px;
    margin: 8px 0 26px 0;
    box-shadow: 0 15px 50px rgba(0,0,0,0.2);
}

.hero-tag {
    color: #45e7c2;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(34px, 5vw, 58px);
    font-weight: 800;
    line-height: 1.08;
    color: white;
    margin: 14px 0;
}

.hero-title span {
    color: #39dfb8;
}

.hero-sub {
    color: #c0d5cd;
    font-size: 16px;
    max-width: 720px;
    line-height: 1.7;
}

.panel {
    background: #101d1a;
    border: 1px solid #23463a;
    border-radius: 18px;
    padding: 22px;
    margin: 10px 0;
}

.metric {
    background: #10231d;
    border: 1px solid #245344;
    border-radius: 16px;
    padding: 18px;
    min-height: 105px;
}

.metric-label {
    color: #a5bbb4;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #3ce0b8;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
    margin-top: 8px;
}

.section-label {
    color: #39dfb8;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 800;
    text-transform: uppercase;
}

div.stButton > button {
    background: linear-gradient(90deg, #17b996, #20d6b0);
    color: #06120f !important;
    border: none;
    border-radius: 11px;
    padding: 11px 22px;
    font-weight: 800;
    transition: all .2s ease;
}

div.stButton > button:hover {
    background: #70f2d2;
    color: #06120f !important;
    transform: translateY(-2px);
    box-shadow: 0 7px 22px rgba(32,214,176,.2);
}

.stTextArea textarea, .stTextInput input,
.stNumberInput input, [data-baseweb="select"] {
    background: #10211c !important;
    color: white !important;
    border: 1px solid #31594b !important;
    border-radius: 10px !important;
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #20d6b0 !important;
}

.stTabs [data-baseweb="tab"] {
    color: #c5d8d1;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #39dfb8 !important;
}

hr {
    border-color: #23463a;
}

.small-note {
    color: #a5bbb4;
    font-size: 12px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

footer {visibility: hidden;}
#MainMenu {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
defaults = {
    "translated_text": "",
    "translation_status": "",
    "transcript": "",
    "summary": ""
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ---------------- TRANSLATION ----------------
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu"
}

def translate_to_english(text, source_language):
    if source_language == "English":
        return text, "English input — no translation required."

    if not TRANSLATION_AVAILABLE:
        return "", "Translation package is unavailable."

    source_code = LANGUAGES[source_language]

    # Try two free translation providers
    errors = []
    for translator in (
        lambda: GoogleTranslator(source=source_code, target="en").translate(text),
        lambda: MyMemoryTranslator(source=source_code, target="en").translate(text)
    ):
        try:
            result = translator()
            if result and result.strip():
                return result.strip(), "Automatic translation completed. Please verify it."
        except Exception as error:
            errors.append(str(error))

    return "", "Automatic translation services are unavailable. Please enter a verified translation manually."

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🇮🇳 BharatVoice")
    st.caption("Healthcare communication assistant")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "Patient Intake", "Doctor Review", "About Project"],
        label_visibility="visible"
    )

    st.divider()
    st.markdown("### <span style='color:#39dfb8'>●</span> SYSTEM STATUS",
                unsafe_allow_html=True)
    st.caption("Dashboard: Active")
    st.caption("Languages: English · Hindi · Gujarati")
    st.caption("Translation: External service")
    st.caption("Doctor approval: Required")

    st.divider()
    st.caption("Built for Whisper Flow × Scaler Hackathon")

# ---------------- HERO ----------------
st.markdown("""
<div class="hero">
    <div class="hero-tag">VOICE FIRST · HEALTHCARE · INCLUSIVE INDIA</div>
    <div class="hero-title">Every voice deserves<br><span>to be understood.</span></div>
    <div class="hero-sub">
        BharatVoice AI helps patients communicate with healthcare teams
        across language barriers — turning patient-reported information
        into doctor-verifiable communication.
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- OVERVIEW ----------------
if page == "Overview":
    st.markdown('<div class="section-label">PLATFORM OVERVIEW</div>',
                unsafe_allow_html=True)
    st.title("Communication, without barriers.")

    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="metric"><div class="metric-label">Supported demo languages</div><div class="metric-value">03</div></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="metric"><div class="metric-label">Communication approach</div><div class="metric-value">Voice-first</div></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="metric"><div class="metric-label">Medical decisions</div><div class="metric-value">Doctor-led</div></div>', unsafe_allow_html=True)

    st.write("")
    left, right = st.columns(2)
    with left:
        st.markdown("""
        <div class="panel">
        <h3>🎙️ Patient communication</h3>
        <p>Capture patient-reported information through voice or text.
        Support English, Hindi and Gujarati in the demo.</p>
        </div>
        """, unsafe_allow_html=True)
    with right:
        st.markdown("""
        <div class="panel">
        <h3>🩺 Doctor review</h3>
        <p>Review and correct translated information before using it
        in a clinical conversation.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="panel">
    <h3>How BharatVoice works</h3>
    <p><b style="color:#39dfb8">01</b> &nbsp; Patient shares information</p>
    <p><b style="color:#39dfb8">02</b> &nbsp; Language translation is attempted</p>
    <p><b style="color:#39dfb8">03</b> &nbsp; Doctor reviews and corrects the content</p>
    <p><b style="color:#39dfb8">04</b> &nbsp; A structured summary is prepared</p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Start with Patient Intake to try the live demonstration.")

# ---------------- PATIENT INTAKE ----------------
elif page == "Patient Intake":
    st.markdown('<div class="section-label">PATIENT WORKSPACE</div>',
                unsafe_allow_html=True)
    st.title("Patient Intake")
    st.caption("Capture what the patient says — do not diagnose or assume.")

    col1, col2 = st.columns(2)
    with col1:
        patient_name = st.text_input("Patient name / Demo ID", value="Demo Patient")
    with col2:
        age = st.number_input("Age", min_value=0, max_value=120, value=25)

    language = st.selectbox(
        "Choose patient's language",
        ["English", "Hindi", "Gujarati"]
    )

    st.markdown("### 🎙️ Voice input")
    st.caption("Record a short sample. Speech recognition requires an internet connection.")
    audio = st.audio_input("Record patient voice")

    if audio and st.button("Convert voice to text"):
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            audio_data = sr.AudioFile(io.BytesIO(audio.getvalue()))
            with audio_data as source:
                recording = recognizer.record(source)

            language_codes = {
                "English": "en-IN",
                "Hindi": "hi-IN",
                "Gujarati": "gu-IN"
            }
            with st.spinner("Recognising speech..."):
                spoken_text = recognizer.recognize_google(
                    recording,
                    language=language_codes[language]
                )
            st.session_state.transcript = spoken_text
            st.success("Speech converted. Please verify the transcript.")
        except Exception:
            st.warning("Voice recognition is unavailable right now. Please use the text input below.")

    st.markdown("### ✍️ Patient's message")
    patient_text = st.text_area(
        "Enter the patient's words in their chosen language",
        value=st.session_state.transcript,
        height=150,
        placeholder="Example: मुझे दो दिन से सिर में दर्द है..."
    )

    if st.button("Translate for doctor", use_container_width=True):
        if not patient_text.strip():
            st.warning("Please enter or record a patient message first.")
        else:
            with st.spinner("Attempting translation..."):
                translated, status = translate_to_english(patient_text, language)
            st.session_state.translated_text = translated
            st.session_state.translation_status = status

    if st.session_state.translation_status:
        st.markdown("### 🌐 Translation result")
        if st.session_state.translated_text:
            st.success(st.session_state.translation_status)
        else:
            st.warning(st.session_state.translation_status)

    st.markdown("### Doctor-verified English version")
    st.caption("If automatic translation fails, enter a translation verified by a bilingual person or qualified interpreter. Do not guess.")
    verified_text = st.text_area(
        "Review and edit the English version",
        value=st.session_state.translated_text,
        height=150,
        key="doctor_translation"
    )

    if st.button("Save for doctor review", use_container_width=True):
        if not patient_text.strip():
            st.warning("Patient message is required.")
        elif not verified_text.strip():
            st.warning("A verified English version is needed before preparing the review summary.")
        else:
            st.session_state.summary = f"""
BHARATVOICE AI — PATIENT COMMUNICATION SUMMARY

Date: {datetime.now().strftime('%d %b %Y, %I:%M %p')}

Patient / Demo ID: {patient_name}
Age: {age}
Patient language: {language}

ORIGINAL PATIENT-REPORTED MESSAGE:
{patient_text}

ENGLISH VERSION FOR DOCTOR REVIEW:
{verified_text}

IMPORTANT:
This is patient-reported information, not a diagnosis.
The English version must be verified by the doctor/interpreter.
No diagnosis or prescription has been generated.
"""
            st.success("Review summary prepared.")

# ---------------- DOCTOR REVIEW ----------------
elif page == "Doctor Review":
    st.markdown('<div class="section-label">CLINICAL REVIEW WORKSPACE</div>',
                unsafe_allow_html=True)
    st.title("Doctor Review")
    st.caption("Review patient-reported information before making clinical decisions.")

    if st.session_state.summary:
        st.markdown('<div class="panel"><h3>Patient communication summary</h3></div>',
                    unsafe_allow_html=True)
        st.text(st.session_state.summary)
        st.download_button(
            "⬇️ Download patient summary",
            data=st.session_state.summary,
            file_name="bharatvoice_patient_summary.txt",
            mime="text/plain",
            use_container_width=True
        )
    else:
        st.info("No patient summary yet. Complete Patient Intake first.")

    st.markdown("""
    <div class="panel">
    <h3>Doctor responsibility</h3>
    <p>Verify the patient's original statement and translated version.
    Correct any errors before using the information in care decisions.</p>
    </div>
    """, unsafe_allow_html=True)

# ---------------- ABOUT ----------------
elif page == "About Project":
    st.markdown('<div class="section-label">OUR MISSION</div>',
                unsafe_allow_html=True)
    st.title("Healthcare communication should include everyone.")

    st.markdown("""
    <div class="panel">
    <h3>🇮🇳 The problem</h3>
    <p>Language differences, literacy barriers and unfamiliar accents can
    make it difficult for patients to explain their concerns.</p>
    <h3>💡 Our solution</h3>
    <p>BharatVoice AI is a voice-first communication assistant that helps
    patients share information in their own language and prepares
    doctor-verifiable English communication.</p>
    <h3>🌱 Our impact</h3>
    <p>More understandable conversations, better access and a more
    inclusive healthcare experience.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Current demo scope")
    st.write("- Patient text intake")
    st.write("- Browser voice recording and attempted speech recognition")
    st.write("- Hindi, Gujarati and English language selection")
    st.write("- Automatic translation attempt with manual fallback")
    st.write("- Doctor-editable English version")
    st.write("- Downloadable patient communication summary")

    st.markdown("### Future development")
    st.write("- Reliable offline translation and speech recognition")
    st.write("- Camera-based OCR translation")
    st.write("- Dialect and accent adaptation")
    st.write("- Doctor voice replies and text-to-speech")
    st.write("- Secure clinic integration and offline queue")

# ---------------- FOOTER ----------------
st.divider()
st.markdown("""
<div style="text-align:center; padding:15px 0 25px 0;">
    <div style="color:#39dfb8; font-family:'Space Grotesk'; font-size:18px; font-weight:700;">
        BharatVoice AI
    </div>
    <div style="color:#a5bbb4; font-size:12px; margin-top:5px;">
        Bridging language barriers. Connecting care.
    </div>
    <div style="color:#78958a; font-size:11px; margin-top:10px;">
        Demo only · Do not enter real patient information · Not a diagnostic or prescribing tool
    </div>
</div>
""", unsafe_allow_html=True)

