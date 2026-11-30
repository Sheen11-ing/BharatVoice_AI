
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

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #07110f;
    color: #f4fffc;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {
    background: #0b1915;
    border-right: 1px solid #25483b;
}

h1,h2,h3,h4 {
    color: white !important;
    font-family: 'Space Grotesk',sans-serif !important;
}

.block-container {
    padding-top: 2rem;
    max-width: 1450px;
}

.brand {
    color: #20d6b0;
    font-size: 25px;
    font-family: 'Space Grotesk';
    font-weight: 800;
}

.header {
    background: linear-gradient(120deg,#112a21,#10201b 65%,#124333);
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

.header-sub {color:#b3c9bf;font-size:14px;}

.panel {
    background:#101d1a;
    border:1px solid #25483b;
    border-radius:17px;
    padding:21px;
    margin-bottom:15px;
}

.stat {
    background:#10231c;
    border:1px solid #285341;
    border-radius:15px;
    padding:17px;
}

.stat-label {
    font-size:12px;
    color:#9db6ac;
    text-transform:uppercase;
    letter-spacing:1px;
}

.stat-value {
    color:#20d6b0;
    font-family:'Space Grotesk';
    font-size:25px;
    font-weight:700;
    margin-top:8px;
}

.section-tag {
    color:#20d6b0;
    text-transform:uppercase;
    font-size:11px;
    letter-spacing:2px;
    font-weight:800;
}

div.stButton > button {
    background:linear-gradient(90deg,#13ae8d,#20d6b0);
    color:#06130f !important;
    border:none;
    border-radius:10px;
    font-weight:800;
    min-height:42px;
    transition:.2s ease;
}

div.stButton > button:hover {
    background:#75f1d1;
    transform:translateY(-2px);
}

.stTextInput input,.stTextArea textarea,
.stNumberInput input,[data-baseweb="select"] {
    background:#10211c !important;
    color:white !important;
    border:1px solid #31594b !important;
    border-radius:10px !important;
}

.stTabs [aria-selected="true"] {color:#20d6b0 !important;}
hr {border-color:#25483b;}
footer,#MainMenu {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION STATE ----------------
defaults = {
    "navigation": "Dashboard",
    "patient_message": "",
    "translated": "",
    "translation_status": "",
    "summary": "",
    "patient_name": "",
    "doctor_reply": "",
    "audio_reply": None,
    "records": [],
    "doctor_notes": "",
    "age": 25,
    "language": "English",
    "concern": "Pain",
    "duration": "",
    "severity": 5
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Gujarati": "gu"
}

# ---------------- HELPERS ----------------
def translate_text(text, language):
    if language == "English":
        return text, "English input. No translation needed."

    if GoogleTranslator is None:
        return "", "Translation package unavailable."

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

    for translator in translators:
        try:
            result = translator()
            if result and result.strip():
                return result.strip(), "Translation received. Doctor verification required."
        except Exception:
            pass

    return "", "Automatic translation unavailable. Enter a verified English translation manually."

def make_summary():
    return f"""
BHARATVOICE AI — PATIENT COMMUNICATION RECORD
Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}

PATIENT
Name / ID: {st.session_state.patient_name}
Age: {st.session_state.age}
Language: {st.session_state.language}

PATIENT-REPORTED DETAILS
Concern: {st.session_state.concern}
Duration: {st.session_state.duration}
Patient-reported severity: {st.session_state.severity}/10

ORIGINAL STATEMENT:
{st.session_state.patient_message}

ENGLISH VERSION FOR DOCTOR:
{st.session_state.translated}

DOCTOR NOTES:
{st.session_state.doctor_notes}

This is patient-reported information, not a diagnosis or prescription.
All translations require verification.
"""

def go_to(destination):
    st.session_state.navigation = destination
    st.rerun()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown('<div class="brand">● BharatVoice</div>', unsafe_allow_html=True)
    st.caption("HEALTHCARE WORKSPACE")
    st.divider()

    st.radio(
        "WORKSPACE",
        [
            "Dashboard",
            "Patient Intake",
            "Doctor Review",
            "Voice Assistant",
            "Emergency Mode",
            "Settings"
        ],
        key="navigation"
    )

    st.divider()
    st.caption("● Dashboard active")
    st.caption("English · Hindi · Gujarati")
    st.caption("Internet required for online services")

page = st.session_state.navigation

# ---------------- HEADER ----------------
st.markdown("""
<div class="header">
    <div class="section-tag">BHARATVOICE / HEALTHCARE AI</div>
    <div class="header-title">Healthcare Workspace</div>
    <div class="header-sub">Patient communication · Translation · Doctor review</div>
</div>
""", unsafe_allow_html=True)

# ---------------- DASHBOARD ----------------
if page == "Dashboard":

    st.markdown('<div class="section-tag">OVERVIEW</div>', unsafe_allow_html=True)
    st.title("Dashboard")

    a,b,c = st.columns(3)

    with a:
        st.markdown(f"""
        <div class="stat">
        <div class="stat-label">Patient records</div>
        <div class="stat-value">{len(st.session_state.records)}</div>
        </div>
        """,unsafe_allow_html=True)

    with b:
        st.markdown("""
        <div class="stat">
        <div class="stat-label">Languages</div>
        <div class="stat-value">03</div>
        </div>
        """,unsafe_allow_html=True)

    with c:
        st.markdown("""
        <div class="stat">
        <div class="stat-label">Workspace</div>
        <div class="stat-value">Active</div>
        </div>
        """,unsafe_allow_html=True)

    st.write("")
    left,right = st.columns(2)

    with left:
        st.markdown('<div class="panel">',unsafe_allow_html=True)
        st.subheader("Quick actions")

        if st.button("＋ New patient intake",use_container_width=True):
            go_to("Patient Intake")

        if st.button("◉ Doctor review",use_container_width=True):
            go_to("Doctor Review")

        if st.button("♪ Voice assistant",use_container_width=True):
            go_to("Voice Assistant")

        if st.button("⚡ Emergency mode",use_container_width=True):
            go_to("Emergency Mode")

        st.markdown('</div>',unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="panel">
        <h3>Language support</h3>
        <p>🇬🇧 English</p>
        <p>🇮🇳 Hindi</p>
        <p>🇮🇳 Gujarati</p>
        <hr>
        <p style="color:#9db6ac;font-size:12px">
        Automatic translation and speech services require internet.
        </p>
        </div>
        """,unsafe_allow_html=True)

    st.subheader("Recent records")

    if st.session_state.records:
        for record in reversed(st.session_state.records[-5:]):
            with st.expander(record["name"]+" · "+record["date"]):
                st.text(record["summary"])
    else:
        st.info("No records created in this session.")

# ---------------- PATIENT INTAKE ----------------
elif page == "Patient Intake":

    st.markdown('<div class="section-tag">PATIENT WORKSPACE</div>',unsafe_allow_html=True)
    st.title("Patient Intake")

    with st.container(border=True):
        st.subheader("Patient profile")

        col1,col2,col3 = st.columns(3)

        with col1:
            st.text_input("Patient name / Demo ID",key="patient_name")

        with col2:
            st.number_input("Age",0,120,key="age")

        with col3:
            st.selectbox(
                "Preferred language",
                ["English","Hindi","Gujarati"],
                key="language"
            )

        st.subheader("Patient-reported details")

        col1,col2 = st.columns(2)

        with col1:
            st.selectbox(
                "Main concern",
                ["Pain","Fever","Cough","Breathing difficulty",
                 "Stomach discomfort","Other"],
                key="concern"
            )

        with col2:
            st.text_input("Duration",key="duration",
                          placeholder="Example: 2 days")

        st.slider(
            "Patient-reported severity",
            0,10,key="severity"
        )

    st.subheader("Voice capture")
    audio = st.audio_input("Record patient statement")

    if audio and st.button("Convert voice to text"):
        try:
            import speech_recognition as sr

            recognizer = sr.Recognizer()
            audio_file = sr.AudioFile(io.BytesIO(audio.getvalue()))

            with audio_file as source:
                recording = recognizer.record(source)

            codes = {
                "English":"en-IN",
                "Hindi":"hi-IN",
                "Gujarati":"gu-IN"
            }

            with st.spinner("Recognising speech..."):
                result = recognizer.recognize_google(
                    recording,
                    language=codes[st.session_state.language]
                )

            st.session_state.patient_message = result
            st.success("Transcript received. Please verify it.")
        except Exception:
            st.warning("Voice recognition unavailable. Type the statement below.")

    st.text_area(
        "Patient's original statement",
        key="patient_message",
        height=130,
        placeholder="Enter the patient's words..."
    )

    if st.button("Translate into English",use_container_width=True):
        if not st.session_state.patient_message.strip():
            st.warning("Enter a patient statement first.")
        else:
            with st.spinner("Attempting translation..."):
                result,status = translate_text(
                    st.session_state.patient_message,
                    st.session_state.language
                )
            st.session_state.translated = result
            st.session_state.translation_status = status

    if st.session_state.translation_status:
        if st.session_state.translated:
            st.success(st.session_state.translation_status)
        else:
            st.warning(st.session_state.translation_status)

    st.subheader("English version for doctor")

    st.caption("Verify the translation. If automatic translation fails, enter a version checked by a bilingual person or interpreter.")

    st.text_area(
        "Editable English version",
        key="translated",
        height=130
    )

    if st.button("Save patient record",use_container_width=True):
        if not st.session_state.patient_message.strip():
            st.warning("Patient statement is required.")
        elif not st.session_state.translated.strip():
            st.warning("A verified English version is required.")
        else:
            summary = make_summary()
            st.session_state.summary = summary

            st.session_state.records.append({
                "name":st.session_state.patient_name or "Demo Patient",
                "date":datetime.now().strftime("%d %b %Y, %I:%M %p"),
                "summary":summary
            })

            st.success("Patient record saved for doctor review.")

# ---------------- DOCTOR REVIEW ----------------
elif page == "Doctor Review":

    st.markdown('<div class="section-tag">CLINICAL WORKSPACE</div>',unsafe_allow_html=True)
    st.title("Doctor Review")

    if st.session_state.summary:

        st.subheader("Patient communication record")
        st.text(st.session_state.summary)

        st.text_area(
            "Doctor's review notes",
            key="doctor_notes",
            height=120
        )

        if st.button("Update review summary"):
            st.session_state.summary = make_summary()
            st.success("Review summary updated.")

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
        <p>✓ Verify English version</p>
        <p>✓ Correct communication errors</p>
        <p>✓ Confirm information with patient</p>
        </div>
        """,unsafe_allow_html=True)

    else:
        st.info("Complete Patient Intake to create a review record.")

# ---------------- VOICE ASSISTANT ----------------
elif page == "Voice Assistant":

    st.markdown('<div class="section-tag">VOICE WORKSPACE</div>',unsafe_allow_html=True)
    st.title("Voice Assistant")

    st.subheader("Doctor-to-patient voice reply")

    reply_language = st.selectbox(
        "Reply language",
        ["English","Hindi","Gujarati"]
    )

    reply = st.text_area(
        "Doctor-approved message",
        placeholder="Enter a message..."
    )

    if st.button("Generate voice reply",use_container_width=True):

        if not reply.strip():
            st.warning("Enter a message first.")

        elif gTTS is None:
            st.error("gTTS package missing. Add gTTS to requirements.txt.")

        else:
            codes = {"English":"en","Hindi":"hi","Gujarati":"gu"}

            try:
                with st.spinner("Generating voice..."):
                    audio_buffer = io.BytesIO()
                    gTTS(
                        text=reply,
                        lang=codes[reply_language]
                    ).write_to_fp(audio_buffer)

                    audio_buffer.seek(0)
                    st.session_state.audio_reply = audio_buffer.getvalue()

                st.success("Voice generated.")

            except Exception:
                st.error("Voice generation unavailable. Check internet connection.")

    if st.session_state.audio_reply:
        st.audio(st.session_state.audio_reply,format="audio/mp3")

        st.download_button(
            "Download voice reply",
            data=st.session_state.audio_reply,
            file_name="doctor_voice_reply.mp3",
            mime="audio/mpeg"
        )

# ---------------- EMERGENCY MODE ----------------
elif page == "Emergency Mode":

    st.markdown('<div class="section-tag">PRIORITY COMMUNICATION</div>',unsafe_allow_html=True)
    st.title("Emergency Communication")

    st.error("If someone is in immediate danger, call emergency services at 112 in India.")

    st.markdown("""
    <div class="panel">
    <h3>Quick communication support</h3>
    <p>Prepare a short statement to help communicate the patient's own words.</p>
    </div>
    """,unsafe_allow_html=True)

    emergency_language = st.selectbox(
        "Patient language",
        ["English","Hindi","Gujarati"]
    )

    emergency_text = st.text_area(
        "Patient's reported concern",
        placeholder="Enter the patient's own words..."
    )

    if st.button("Prepare emergency statement"):
        if emergency_text.strip():
            st.session_state.emergency_statement = emergency_text
            st.success("Statement prepared.")
            st.text_area(
                "Statement",
                value=st.session_state.emergency_statement,
                key="emergency_output"
            )
        else:
            st.warning("Enter a patient statement.")

# ---------------- SETTINGS ----------------
elif page == "Settings":

    st.markdown('<div class="section-tag">PREFERENCES</div>',unsafe_allow_html=True)
    st.title("Settings")

    st.subheader("Application")
    st.write("BharatVoice AI")
    st.write("Theme: Teal Green / Dark")
    st.write("Languages: English, Hindi, Gujarati")

    st.subheader("Privacy")
    st.warning(
        "Demo records are kept in temporary session memory. "
        "This is not a secure clinical records system. Use fictional information only."
    )

    if st.button("Clear current session records"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ---------------- FOOTER ----------------
st.divider()
st.caption("BharatVoice AI · Demo environment · Not a diagnostic or prescribing tool")



