# BharatVoice AI — Starter Project

A Python-first prototype for multilingual healthcare communication.

## Current starter scope
- Streamlit dashboard shell
- FastAPI health-check backend
- Docker Compose setup
- Environment configuration template

Clinical safety: this prototype is for communication support only. It does not diagnose, prescribe, or replace a clinician. Do not use real patient data until security, consent, access control, and deployment have been reviewed.

## Run locally
1. Install Python 3.11+ and Git.
2. Create a virtual environment:
   - Windows: `py -3.11 -m venv .venv`
   - Activate: `.venv\Scripts\activate`
3. Install: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env`.
5. Start the API in terminal 1: `uvicorn backend.main:app --reload --port 8000`
6. Start the dashboard in terminal 2: `streamlit run frontend/app.py`

Open Streamlit at http://localhost:8501 and API docs at http://localhost:8000/docs.

## Run with Docker
`docker compose up --build`

## Next development stages
1. Patient voice capture and speech-to-text
2. Translation and text-to-speech
3. Structured intake and uncertainty handling
4. Doctor review/approval workflow
5. OCR camera translation
6. Encryption, offline queue, access controls and tests
