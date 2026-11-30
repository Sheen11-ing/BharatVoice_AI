import streamlit as st

st.set_page_config(
    page_title="BharatVoice AI",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #fffdf7; }
    [data-testid="stSidebar"] { background: #fff5d8; }
    .hero {
        background: linear-gradient(110deg, #fff1bd, #fffaf0);
        border: 1px solid #f0d98b;
        padding: 1.5rem;
        border-radius: 18px;
    }
    .muted { color: #6b6250; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.sidebar.title("🩺 BharatVoice AI")
role = st.sidebar.selectbox("Choose workspace", ["Patient", "Doctor"])
language = st.sidebar.selectbox("Dashboard language", ["English", "ગુજરાતી", "हिन्दी"])

st.markdown(
    """
    <div class="hero">
      <h1>સાંભળો. સમજો. જોડાઓ.</h1>
      <h3>BharatVoice AI</h3>
      <p class="muted">Your voice. Your language. Your healthcare.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.info("Prototype starter: voice recognition, translation and clinical workflows will be added in the next build stages.")

left, right = st.columns(2)
with left:
    st.subheader("🎙️ Patient communication")
    st.write("Speak naturally in Gujarati, Hindi or English.")
    st.button("Start patient intake", use_container_width=True, disabled=True)
with right:
    st.subheader("🩺 Doctor workspace")
    st.write("Review patient-reported information and confirm the summary.")
    st.button("Open doctor queue", use_container_width=True, disabled=True)

st.divider()
st.caption(f"Workspace: {role} · Dashboard language: {language}")
st.warning("For demonstration only. No diagnosis or prescription is generated. Do not enter real patient information in this starter.")
