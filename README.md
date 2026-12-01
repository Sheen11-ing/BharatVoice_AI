# BharatVoice AI

**Voice-first, multilingual healthcare communication prototype** built in Python with Flask.

BharatVoice AI helps patients communicate patient-reported information across language barriers. It is a communication-support prototype, not a diagnostic or prescribing system.

## Implemented features

- Patient registration and login with securely hashed passwords.
- Patient and doctor roles. Public registration creates patient accounts only; an optional doctor account can be provisioned with environment variables.
- Automatic source-language detection (best-effort) and translation using the online Google Translate service.
- Browser speech input where supported (Web Speech API).
- OCR text extraction from uploaded images using Tesseract.
- Consent-gated record saving with Fernet encryption at rest.
- Patient record history and doctor review endpoint.
- Emergency keyword flagging (not a medical triage system).
- Docker setup with persistent database and encryption-key storage.

## Important limitations

- Translation uses an **online** Google Translate service through `deep-translator`; it is not offline and can fail without internet.
- Browser speech recognition depends on browser/device support and may use an online service.
- OCR requires Tesseract. Docker installs English, Hindi and Gujarati language data.
- Emergency keyword detection is a basic demo alert. It cannot detect every emergency or replace emergency services.
- This is a hackathon prototype. Do not enter real patient information or use it for clinical decisions or production healthcare deployment without security, privacy, consent and clinical review.

## Run locally (Windows PowerShell)

From the repository root:

```powershell
cd BV-ai
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python app.py
```

Open http://127.0.0.1:5000

For macOS/Linux, use `python3 -m venv .venv`, activate it, install requirements, set `SECRET_KEY` to a long random value, and run `python app.py`.

## Optional doctor account for a supervised demo

Doctor self-registration is intentionally disabled. Before starting the app, set these environment variables:

```powershell
$env:BOOTSTRAP_DOCTOR_EMAIL = "doctor@example.com"
$env:BOOTSTRAP_DOCTOR_PASSWORD = "use-a-unique-long-password"
$env:BOOTSTRAP_DOCTOR_NAME = "Demo Doctor"
python app.py
```

The doctor account is created once if the email does not already exist. Keep the credentials private. Patient users can register through the dashboard.

## Run with Docker

From the `BV-ai` folder, copy `.env.example` to `.env`, replace the placeholder `SECRET_KEY` with a long random value, then run:

```bash
docker compose up --build
```

Open http://localhost:5000. The SQLite database and encryption keys persist in the `bharatvoice_data` Docker volume. Do not commit your real `.env` file.

Health check: http://localhost:5000/health

## Project structure

```
BV-ai/
  app.py
  requirements.txt
  Dockerfile
  docker-compose.yml
  .dockerignore
  .env.example
  templates/
    index.html
  data/             # generated locally; never commit
```

## Safety

BharatVoice AI supports communication and documentation only. It does not diagnose, recommend treatment, or prescribe medication. All translations and extracted text must be checked by a qualified healthcare professional. In an emergency in India, contact 112.
