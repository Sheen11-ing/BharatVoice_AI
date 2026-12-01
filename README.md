# BharatVoice AI

**Voice-first, multilingual healthcare communication prototype** built in Python with Flask.

BharatVoice AI helps patients communicate patient-reported information across language barriers. It is a communication-support prototype, not a diagnostic or prescribing system.

## Implemented in this repository

- Patient account registration and login (passwords hashed with Werkzeug).
- Patient/doctor session roles; public registration creates patient accounts only.
- Gujarati, Hindi, English and other Google Translate-supported target languages.
- Automatic source-language detection (best-effort).
- Speech input in supported desktop browsers using the browser Web Speech API.
- OCR text extraction from uploaded images using Tesseract.
- Consent-gated patient record saving with Fernet encryption at rest.
- Patient record history and doctor review endpoint.
- Emergency keyword flagging (not a medical triage system).
- Docker image, persistent data volume and health endpoint.

## Important limitations (please read)

- Translation uses the online Google Translate service through `deep-translator`; it is **not offline translation** and may fail without internet.
- Browser speech recognition support depends on the browser/device and may use an online service.
- OCR requires Tesseract; the Docker image installs English, Hindi and Gujarati language data.
- The emergency keyword flag is only a demo alert. It cannot detect all emergencies or replace emergency services.
- Doctor accounts are not self-registered. Create/provision doctor access separately before a supervised demo.
- This is a hackathon prototype. Do not enter real patient information or deploy for clinical use without a security, privacy, consent and clinical review.

## Run locally (Windows PowerShell)

1. Install Python 3.11+ and Tesseract OCR (for OCR feature).
2. Open a terminal in the `BV-ai` folder:
   ```powershell
   cd BV-ai
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   $env:SECRET_KEY = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
   python app.py
   ```
3. Open http://127.0.0.1:5000

For macOS/Linux, create and activate a virtual environment with `python3 -m venv .venv`, install requirements, set `SECRET_KEY` to a long random value, then run `python app.py`.

## Run with Docker

From the `BV-ai` folder, create a `.env` file containing a unique random secret:

```env
SECRET_KEY=your-long-random-secret-value
```

Then run:

```bash
docker compose up --build
```

Open http://localhost:5000. The SQLite database and encryption keys persist in the `bharatvoice_data` Docker volume. Keep the `.env` file private and never commit it.

Health check: http://localhost:5000/health

## Repository structure

```
BV-ai/
  app.py
  requirements.txt
  Dockerfile
  docker-compose.yml
  .env.example
  templates/
    index.html
  data/             # created automatically; do not commit
  uploads/          # temporary directory; do not commit
```

## Safety

BharatVoice AI only supports communication and documentation. It does not diagnose, recommend treatment, or prescribe medication. All translations and extracted text must be checked by a qualified healthcare professional. In an emergency, contact local emergency services (112 in India).
