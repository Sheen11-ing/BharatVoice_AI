
import streamlit as st
import io
from datetime import datetime

try:
    from deep_translator import GoogleTranslator, MyMemoryTranslator
except ImportError:
    GoogleTranslator = None
    MyMemoryTranslator = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #07110f;
    --panel: #101d1a;
    --panel2: #142720;
    --teal: #20d6b0;
    --white: #f4fffc;
    --muted: #9db6ac;
    --border: #25483b;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg);
    color: var(--white);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0b1915;
    border-right: 1px solid var(--border);
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: white !important;
}

p, label, span {
    color: inherit;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

.brand {
    color: var(--teal);
    font-size: 24px;
    font-family: 'Space Grotesk';
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-small {
    color: var(--muted);
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.header {
    background: linear-gradient(120deg, #112a21, #10201b 65%, #124333);
    border: 1px solid #285b49;
    border-radius: 22px;
    padding: 28px;
    margin-bottom: 24px;
}

.header-title {
    font-family: 'Space Grotesk';
    font-size: 34px;
    font-weight: 800;
    color: white;
}

.header-sub {
    color: #b3c9bf;
    font-size: 14px;
    margin-top: 6px;
}

.panel {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 17px;
    padding: 21px;
    margin-bottom: 15px;
}

.stat {
    background: #10231c;
    border: 1px solid #285341;
    border-radius: 15px;
    padding: 17px;
}

.stat-label {
    font-size: 12px;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1px;
}

.stat-value {
    color: var(--teal);
    font-family: 'Space Grotesk';
    font-size: 25px;
    font-weight: 700;
    margin-top: 8px;
}

.section-tag {
    color: var(--teal);
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 800;
}

div.stButton > button {
    background: linear-gradient(90deg, #13ae8d, #20d6b0);
    color: #06130f !important;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    min-height: 42px;
    transition: .2s ease;
}

div.stButton > button:hover {
    background: #75f1d1;
    transform: translateY(-2px);
}

.stTextInput input, .stTextArea textarea,
.stNumberInput input, [data-baseweb="select"] {
    background: #10211c !important;
    color: white !important;
    border: 1px solid #31594b !important;
    border-radius: 10px !important;
}

.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--teal) !important;
}

.stTabs [data-baseweb="tab"] {
    color: #b7cfc4;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: var(--teal) !important;
}

[data-testid="stMetric"] {
    background: #10231c;
    border: 1px solid #285341;
    padding: 15px;
    border-radius: 13px;
}

[data-testid="stMetricValue"] {
    color: var(--teal);
}

hr {
    border-color: var(--border);
}

.small {
    color: var(--muted);
    font-size: 12px;
}

footer, #MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

# ---------------- STATE ----------------
defaults = {
    "patient_message": "",
    "translated": "",
    "translation_status": "",
    "summary": "",
    "patient_name": "",
    "doctor_reply": "",
    "audio_reply": None,
    "records": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu"
}

# ---------------- FUNCTIONS ----------------
def translate_text(text, language):
    if language == "English":
        return text, "English input."

    if GoogleTranslator is None:
        return "", "Translation package is missing."

    errors = []

    translators = [
        lambda: GoogleTranslator(
            source=LANGUAGES[language], target="en"
        ).translate(text)
    ]

    if MyMemoryTranslator:
        translators.append(
            lambda: MyMemoryTranslator(
                source=LANGUAGES[language], target="en"
            ).translate(text)
        )

    for translate in translators:
        try:
            result = translate()
            if result and result.strip():
                return result.strip(), "Translation received. Doctor verification required."
        except Exception as error:
            errors.append(str(error))

    return "", "Automatic translation unavailable. Use a verified manual translation."

def make_summary():
    return f"""
BHARATVOICE AI — PATIENT RECORD
--------------------------------
Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}

PATIENT
Name / ID: {st.session_state.patient_name}
Age: {st.session_state.get('age', '')}
Language: {st.session_state.get('language', '')}

PATIENT-REPORTED INFORMATION
Concern: {st.session_state.get('concern', '')}
Duration: {st.session_state.get('duration', '')}
Severity reported: {st.session_state.get('severity', '')}/10

Original statement:
{st.session_state.patient_message}

English version for doctor review:
{st.session_state.translated}

DOCTOR NOTES
{st.session_state.get('doctor_notes', '')}

This record contains patient-reported information.
It is not a diagnosis or prescription.
The doctor must independently verify all information.
"""

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown('<div class="brand">● BharatVoice</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-small">Healthcare workspace</div>', unsafe_allow_html=True)
    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Dashboard",
            "Patient Intake",
            "Doctor Review",
            "Voice Assistant",
            "Emergency Mode",
            "Settings"
        ]
    )

    st.divider()
    st.markdown("**SYSTEM**")
    st.caption("● Dashboard active")
    st.caption("Languages: EN · HI · GU")
    st.caption("Translation: Internet required")

    st.divider()
    st.caption("BharatVoice AI · Demo")

# ---------------- TOP HEADER ----------------
st.markdown("""
<div class="header">
    <div class="section-tag">BHARATVOICE / HEALTHCARE AI</div>
    <div class="header-title">Healthcare Workspace</div>
    <div class="header-sub">
        Patient communication · Translation · Doctor review
    </div>
</div>
""", unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    st.markdown('<div class="section-tag">OVERVIEW</div>', unsafe_allow_html=True)
    st.title("Dashboard")

    a, b, c = st.columns(3)

    with a:
        st.markdown(f"""
        <div class="stat">
        <div class="stat-label">Patient records</div>
        <div class="stat-value">{len(st.session_state.records)}</div>
        </div>""", unsafe_allow_html=True)

    with b:
        st.markdown("""
        <div class="stat">
        <div class="stat-label">Languages</div>
        <div class="stat-value">03</div>
        </div>""", unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="stat">
        <div class="stat-label">Workspace</div>
        <div class="stat-value">Active</div>
        </div>""", unsafe_allow_html=True)

    st.write("")
    left, right = st.columns([1.4, 1])

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Quick actions")
        if st.button("＋  New patient intake", use_container_width=True):
            st.session_state.patient_message = ""
            st.session_state.translated = ""
            st.session_state.translation_status = ""
            st.session_state.page_request = "Patient Intake"
            st.rerun()
        if st.button("◉  Open doctor review", use_container_width=True):
            st.session_state.page_request = "Doctor Review"
            st.rerun()
        if st.button("♪  Voice assistant", use_container_width=True):
            st.session_state.page_request = "Voice Assistant"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="panel">
        <h3>Language support</h3>
        <p>🇬🇧 English</p>
        <p>🇮🇳 Hindi</p>
        <p>🇮🇳 Gujarati</p>
        <hr>
        <p class="small">Automatic translation requires an internet connection and may not always be available.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("Recent records")

    if st.session_state.records:
        for record in reversed(st.session_state.records[-5:]):
            with st.expander(record["name"] + " · " + record["date"]):
                st.text(record["summary"])
    else:
        st.info("No patient records created in this session yet.")

# ---------------- PATIENT INTAKE ----------------
elif page == "Patient Intake":
    st.markdown('<div class="section-tag">PATIENT WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Patient Intake")
    st.caption("Capture the patient's own words and verify every translation.")

    with st.container(border=True):
        st.subheader("Patient profile")
        col1, col2, col3 = st.columns(3)

        with col1:
            name = st.text_input("Patient name / Demo ID", key="patient_name")

        with col2:
            age = st.number_input("Age", 0, 120, 25, key="age")

        with col3:
            language = st.selectbox(
                "Preferred language",
                ["English", "Hindi", "Gujarati"],
                key="language"
            )

        st.subheader("Patient-reported details")
        col1, col2 = st.columns(2)

        with col1:
            concern = st.selectbox(
                "Main concern",
                ["Pain", "Fever", "Cough", "Breathing difficulty",
                 "Stomach discomfort", "Other"],
                key="concern"
            )

        with col2:
            duration = st.text_input(
                "Duration (as reported)",
                placeholder="Example: 2 days",
                key="duration"
            )

        severity = st.slider(
            "Patient-reported severity",
            0, 10, 5,
            key="severity"
        )

        st.caption("This is the patient's own rating, not an AI assessment.")

    st.subheader("Voice capture")

    audio = st.audio_input("Record patient's statement")

    if audio and st.button("Convert voice to text"):
        try:
            import speech_recognition as sr

            recognizer = sr.Recognizer()
            audio_file = sr.AudioFile(io.BytesIO(audio.getvalue()))

            with audio_file as source:
                recording = recognizer.record(source)

            codes = {
                "English": "en-IN",
                "Hindi": "hi-IN",
                "Gujarati": "gu-IN"
            }

            with st.spinner("Recognising speech..."):
                result = recognizer.recognize_google(
                    recording,
                    language=codes[language]
                )

            st.session_state.patient_message = result
            st.success("Transcript received. Please check it for errors.")

        except Exception:
            st.warning("Voice recognition unavailable. Please enter the message manually.")

    patient_message = st.text_area(
        "Patient's original statement",
        key="patient_message",
        height=130,
        placeholder="Type the patient's words here..."
    )

    if st.button("Translate into English", use_container_width=True):
        if not patient_message.strip():
            st.warning("Enter a patient statement first.")
        else:
            with st.spinner("Attempting translation..."):
                result, status = translate_text(patient_message, language)

            st.session_state.translated = result
            st.session_state.translation_status = status

    if st.session_state.translation_status:
        if st.session_state.translated:
            st.success(st.session_state.translation_status)
        else:
            st.warning(st.session_state.translation_status)

    st.subheader("English version for doctor")

    st.caption("Verify this translation. If automatic translation fails, enter a version checked by a bilingual person or interpreter.")

    st.text_area(
        "Editable English version",
        key="translated",
        height=130
    )

    if st.button("Save patient record", use_container_width=True):
        if not patient_message.strip():
            st.warning("Patient statement is required.")
        elif not st.session_state.translated.strip():
            st.warning("A verified English version is required.")
        else:
            summary = make_summary()
            st.session_state.summary = summary

            st.session_state.records.append({
                "name": name or "Demo Patient",
                "date": datetime.now().strftime("%d %b %Y, %I:%M %p"),
                "summary": summary
            })

            st.success("Patient record saved for doctor review.")

# ---------------- DOCTOR REVIEW ----------------
elif page == "Doctor Review":
    st.markdown('<div class="section-tag">CLINICAL WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Doctor Review")

    if st.session_state.summary:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Patient communication record")
        st.text(st.session_state.summary)
        st.markdown('</div>', unsafe_allow_html=True)

        edited_notes = st.text_area(
            "Doctor's review notes",
            key="doctor_notes",
            height=120
        )

        if st.button("Update review summary"):
            st.session_state.summary = make_summary()
            st.success("Review notes updated.")

        st.download_button(
            "Download patient record",
            data=st.session_state.summary,
            file_name="BharatVoice_Patient_Record.txt",
            mime="text/plain",
            use_container_width=True
        )

        st.markdown("""
        <div class="panel">
        <h3>Review checklist</h3>
        <p>✓ Check original patient statement</p>
        <p>✓ Verify the English version</p>
        <p>✓ Correct any communication errors</p>
        <p>✓ Confirm information with the patient</p>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.info("Complete Patient Intake to create a record for review.")

# ---------------- VOICE ASSISTANT ----------------
elif page == "Voice Assistant":
    st.markdown('<div class="section-tag">VOICE WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Voice Assistant")

    st.markdown("""
    <div class="panel">
    <h3>Doctor-to-patient voice reply</h3>
    <p>Prepare a simple spoken response in the patient's selected language.</p>
    </div>
    """, unsafe_allow_html=True)

    reply_language = st.selectbox(
        "Reply language",
        ["English", "Hindi", "Gujarati"]
    )

    reply = st.text_area(
        "Doctor's message",
        placeholder="Enter a doctor-approved message..."
    )

    if st.button("Generate voice reply", use_container_width=True):
        if not reply.strip():
            st.warning("Enter a message first.")
        elif gTTS is None:
            st.error("Install gTTS in requirements.txt.")
        else:
            codes = {
                "English": "en",
                "Hindi": "hi",
                "Gujarati": "gu"
            }
            try:
                with st.spinner("Generating speech..."):
                    audio_buffer = io.BytesIO()
                    gTTS(text=reply, lang=codes[reply_language]).write_to_fp(audio_buffer)
                    audio_buffer.seek(0)
                    st.session_state.audio_reply = audio_buffer.getvalue()
                    st.session_state.doctor_reply = reply
                st.success("Voice generated.")
            except Exception:
                st.error("Voice generation unavailable. Check internet connectivity.")

    if st.session_state.audio_reply:
        st.audio(st.session_state.audio_reply, format="audio/mp3")
        st.download_button(
            "Download voice reply",
            data=st.session_state.audio_reply,
            file_name="doctor_voice_reply.mp3",
            mime="audio/mpeg"
        )

# ---------------- EMERGENCY MODE ----------------
elif page == "Emergency Mode":
    st.markdown('<div class="section-tag">PRIORITY COMMUNICATION</div>', unsafe_allow_html=True)
    st.title("Emergency Communication")

    st.error("Emergency support is not a substitute for emergency medical services.")

    st.markdown("""
    <div class="panel">
    <h3>Emergency communication support</h3>
    <p>Use short, clear statements to help communicate essential information.</p>
    <p><b>Emergency services in India: 112</b></p>
    </div>
    """, unsafe_allow_html=True)

    emergency_language = st.selectbox(
        "Patient's language",
        ["English", "Hindi", "Gujarati"]
    )

    emergency_text = st.text_area(
        "What does the patient need to communicate?",
        placeholder="Enter only information reported by the patient..."
    )

    if st.button("Prepare emergency statement"):
        if emergency_text.strip():
            st.text_area(
                "Statement to communicate",
                value=emergency_text,
                height=100
            )
            st.info("Read this statement to emergency staff. Do not delay contacting emergency services.")
        else:
            st.warning("Enter the patient's statement.")

    st.caption("If someone may be in immediate danger, contact emergency services at 112 now.")

# ---------------- SETTINGS ----------------
elif page == "Settings":
    st.markdown('<div class="section-tag">PREFERENCES</div>', unsafe_allow_html=True)
    st.title("Settings")

    st.subheader("Application")
    st.write("Application: BharatVoice AI")
    st.write("Interface: Teal Green / Dark")
    st.write("Supported demo languages: English, Hindi, Gujarati")

    st.subheader("Privacy")
    st.warning(
        "This demo stores records in temporary application session memory. "
        "It is not a secure clinical record system. Use fictional information only."
    )

    if st.button("Clear current session records"):
        for key in defaults:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption("BharatVoice AI  ·  Demo environment")


