# 🇮🇳 BharatVoice AI
### Breaking Language Barriers in Healthcare Through Voice-First AI

BharatVoice AI is a multilingual, voice-first healthcare communication assistant designed to help patients communicate with doctors and healthcare staff in their preferred Indian languages.

It reduces communication barriers caused by language differences, literacy limitations, regional accents and poor connectivity.

## 🚀 Problem Statement

Millions of patients in India struggle to explain their symptoms and understand medical instructions because of language barriers. This can lead to confusion, incomplete information and communication gaps between patients and healthcare professionals.

## 💡 Our Solution

BharatVoice AI uses AI-powered speech recognition, translation and text-to-speech to make healthcare communication easier, faster and more accessible.

It also converts patient responses into structured summaries that doctors can review and verify.

## ✨ Key Features

- 🎙️ **Voice-First Patient Intake:** Patients can describe their concerns naturally through voice.
- 🌐 **Multilingual Communication:** Supports Gujarati, Hindi and English for the core demo.
- 🔄 **Speech Translation:** Converts spoken information into another supported language.
- 📸 **Camera-Based Translation (OCR):** Extracts and translates text from images.
- 🗣️ **Text-to-Speech:** Reads translated information aloud.
- 🧠 **Dialect & Accent Adaptation:** Helps handle regional pronunciation and language variations.
- 🚨 **Emergency Communication Mode:** Prioritizes essential communication during emergencies.
- ⚠️ **Miscommunication Detection:** Identifies unclear or potentially misunderstood information.
- 🔁 **Repeat, Pause & Simplify:** Allows users to repeat, pause or simplify translated information.
- 🩺 **Doctor-Verified Summaries:** Creates structured patient-reported information for medical staff to review.

## 🛠️ Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **Backend:** FastAPI
- **AI & Language Processing:** Speech Recognition, Translation, NLP and OCR
- **Containerization:** Docker and Docker Compose
- **API Documentation:** FastAPI Swagger UI

# BharatVoice AI

BharatVoice AI is a voice-first, multilingual healthcare communication assistant.

## Features
- Gujarati, Hindi, English and major Indian language support
- Voice input using Chrome/Edge speech recognition
- Translation engine using Google Translate
- OCR for prescriptions using Tesseract
- Encrypted local health records
- Doctor review, edit and approval workflow
- Emergency keyword detection and Call 112
- Offline-ready sync queue
- Role-based access for patients, doctors and admins
- 22 Scheduled Languages of India plus English

## Run locally
```bash
pip install -r requirements.txt
python app.py
```

Open: http://localhost:5000

## Run with Docker
```bash
docker compose up --build
```

Open: http://localhost:5000

## Important
This system assists communication only. It does not diagnose, prescribe, or replace a qualified doctor.
