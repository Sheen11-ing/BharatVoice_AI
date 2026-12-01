import base64
import datetime
import hashlib
import json
import os
import re
import sqlite3
import time
from flask import Flask, jsonify, render_template, request, session
from cryptography.fernet import Fernet

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

DB = "bharatvoice.db"
KEY_FILE = "local_key.key"

if not os.path.exists(KEY_FILE):
    with open(KEY_FILE, "wb") as f:
        f.write(Fernet.generate_key())

with open(KEY_FILE, "rb") as f:
    cipher = Fernet(f.read())

LANGUAGES = {
    "Assamese": "Assam", "Bengali": "West Bengal", "Bodo": "Assam",
    "Dogri": "Jammu & Kashmir", "Gujarati": "Gujarat", "Hindi": "Multiple states",
    "Kannada": "Karnataka", "Kashmiri": "Jammu & Kashmir", "Konkani": "Goa",
    "Maithili": "Bihar", "Malayalam": "Kerala", "Manipuri": "Manipur",
    "Marathi": "Maharashtra", "Nepali": "Sikkim", "Odia": "Odisha",
    "Punjabi": "Punjab", "Sanskrit": "Traditional", "Santali": "Jharkhand",
    "Sindhi": "Sindhi community", "Tamil": "Tamil Nadu", "Telugu": "Andhra Pradesh, Telangana",
    "Urdu": "Multiple states", "English": "Pan-India"
}

PHRASES = {
    "I have stomach pain": {
        "gu": "મને પેટમાં દુખાવો છે",
        "hi": "मुझे पेट में दर्द है",
        "bn": "আমার পেটে ব্যথা আছে",
        "mr": "मला पोटात दुखतं आहे",
        "ta": "எனக்கு வயிற்று வலி உள்ளது",
        "te": "నాకు కడుపులో నొప్పి ఉంది",
        "kn": "ನನಗೆ ಹೊಟ್ಟೆ ನೋವು ಇದೆ",
        "ml": "എനിക്ക് വയറുവേദനയുണ്ട്",
        "pa": "ਮੈਨੂੰ ਪੇਟ ਵਿੱਚ ਦਰਦ ਹੈ",
        "or": "ମୋର ପେଟରେ ଯନ୍ତ୍ରଣା ଅଛି"
    },
    "I have fever": {
        "gu": "મને તાવ છે", "hi": "मुझे बुखार है", "bn": "আমার জ্বর আছে",
        "mr": "मला ताप आहे", "ta": "எனக்கு காய்ச்சல் உள்ளது",
        "te": "నాకు జ్వరం ఉంది", "kn": "ನನಗೆ ಜ್ವರ ಇದೆ",
        "ml": "എനിക്ക് പനിയുണ്ട്", "pa": "ਮੈਨੂੰ ਬੁਖਾਰ ਹੈ", "or": "ମୋର ଜ୍ୱର ଅଛି"
    },
    "I need a doctor": {
        "gu": "મને ડૉક્ટરની જરૂર છે", "hi": "मुझे डॉक्टर की ज़रूरत है",
        "bn": "আমার ডাক্তার দরকার", "mr": "मला डॉक्टरची गरज आहे",
        "ta": "எனக்கு மருத்துவர் தேவை", "te": "నాకు వైద్యుడు కావాలి",
        "kn": "ನನಗೆ ವೈದ್ಯರ ಅಗತ್ಯವಿದೆ", "ml": "എനിക്ക് ഡോക്ടറെ വേണം",
        "pa": "ਮੈਨੂੰ ਡਾਕਟਰ ਦੀ ਲੋੜ ਹੈ", "or": "ମୋର ଡାକ୍ତର ଦରକାର"
    },
    "I have chest pain": {
        "gu": "મને છાતીમાં દુખાવો છે", "hi": "मुझे सीने में दर्द है",
        "bn": "আমার বুকে ব্যথা আছে", "mr": "मला छातीत दुखतं आहे",
        "ta": "எனக்கு நெஞ்சு வலி உள்ளது", "te": "నాకు ఛాతీలో నొప్పి ఉంది",
        "kn": "ನನಗೆ ಎದೆ ನೋವು ಇದೆ", "ml": "എനിക്ക് നെഞ്ചുവേദനയുണ്ട്",
        "pa": "ਮੈਨੂੰ ਛਾਤੀ ਵਿੱਚ ਦਰਦ ਹੈ", "or": "ମୋର ଛାତିରେ ଯନ୍ତ୍ରଣା ଅଛି"
    }
}

EMERGENCY_WORDS = [
    "chest pain", "breathing", "breathless", "unconscious", "bleeding",
    "severe", "emergency", "suicide", "stroke", "છાતીમાં", "શ્વાસ",
    "રક્ત", "બેહોશ", "सीने", "सांस", "खून", "बेहोश"
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE, password_hash TEXT, role TEXT
    );
    CREATE TABLE IF NOT EXISTS consents(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT, consent INTEGER, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, language TEXT, transcript_enc TEXT,
        summary TEXT, status TEXT, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS messages(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER, sender TEXT, text TEXT,
        approved INTEGER DEFAULT 0, created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS sync_queue(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        payload_enc TEXT, synced INTEGER DEFAULT 0, created_at TEXT
    );
    """)
    pw = hashlib.sha256("doctor123".encode()).hexdigest()
    con.execute("INSERT OR IGNORE INTO users(username,password_hash,role) VALUES(?,?,?)",
                ("doctor", pw, "doctor"))
    con.commit()
    con.close()

def enc(text):
    return cipher.encrypt(text.encode()).decode()

def dec(text):
    return cipher.decrypt(text.encode()).decode()

def detect_language(text):
    t = text.lower()
    if any(w in t for w in ["mara", "pet ma", "dukhhe", "che", "gujarat"]):
        return "Gujarati"
    if any(w in t for w in ["mujhe", "pet mein", "dard", "hai", "hindi"]):
        return "Hindi"
    if re.search(r"[\u0A80-\u0AFF]", text):
        return "Gujarati"
    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi"
    return "English"

def translate_text(text, target="en"):
    lang = detect_language(text)
    for english, translations in PHRASES.items():
        if text.strip().lower() in [v.lower() for v in translations.values()]:
            if target == "en":
                return english, lang
            return translations.get(target[:2], english), lang
    if lang == "Gujarati":
        return "Possible stomach pain reported. Doctor verification required.", lang
    if lang == "Hindi":
        return "Possible abdominal pain reported. Doctor verification required.", lang
    return text, lang

def is_emergency(text):
    low = text.lower()
    return any(word in low for word in EMERGENCY_WORDS)

@app.route("/")
def home():
    return render_template("index.html", languages=LANGUAGES)

@app.route("/api/languages")
def api_languages():
    return jsonify(LANGUAGES)

@app.route("/api/translate", methods=["POST"])
def api_translate():
    data = request.get_json()
    text = data.get("text", "").strip()
    target = data.get("target", "en")
    if not text:
        return jsonify({"error": "Please enter text"}), 400
    start = time.time()
    translated, detected = translate_text(text, target)
    emergency = is_emergency(text)
    return jsonify({
        "original": text,
        "detected_language": detected,
        "translation": translated,
        "emergency": emergency,
        "confidence": "medium",
        "latency_ms": round((time.time() - start) * 1000, 2),
        "status": "unconfirmed"
    })

@app.route("/api/followups", methods=["POST"])
def followups():
    text = request.get_json().get("text", "")
    qs = []
    if "pain" in text.lower() or "દુખાવો" in text:
        qs = ["Where is the pain and how severe is it?",
              "When did it start and do you have fever, vomiting or bleeding?"]
    else:
        qs = ["What symptoms are you experiencing?",
              "When did the problem start?"]
    return jsonify({"followups": qs})

@app.route("/api/patient", methods=["POST"])
def add_patient():
    data = request.get_json()
    name = data.get("name", "Anonymous Patient")
    language = data.get("language", "Gujarati")
    transcript = data.get("transcript", "")
    summary = data.get("summary", "")
    if not transcript:
        return jsonify({"error": "Transcript required"}), 400
    con = db()
    cur = con.execute(
        "INSERT INTO patients(name,language,transcript_enc,summary,status,created_at) VALUES(?,?,?,?,?,?)",
        (name, language, enc(transcript), summary, "pending_review",
         datetime.datetime.now().isoformat()))
    patient_id = cur.lastrowid
    con.execute(
        "INSERT INTO messages(patient_id,sender,text,approved,created_at) VALUES(?,?,?,?,?)",
        (patient_id, "patient", transcript, 0, datetime.datetime.now().isoformat()))
    if is_emergency(transcript):
        con.execute(
            "INSERT INTO messages(patient_id,sender,text,approved,created_at) VALUES(?,?,?,?,?)",
            (patient_id, "system", "EMERGENCY ALERT: Possible urgent symptoms detected.", 0,
             datetime.datetime.now().isoformat()))
    con.commit()
    con.close()
    return jsonify({"patient_id": patient_id, "status": "queued_for_doctor"})

@app.route("/api/queue")
def queue():
    con = db()
    rows = con.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    result = []
    for r in rows:
        result.append({
            "id": r["id"], "name": r["name"], "language": r["language"],
            "transcript": dec(r["transcript_enc"]), "summary": r["summary"],
            "status": r["status"], "created_at": r["created_at"]
        })
    con.close()
    return jsonify(result)

@app.route("/api/approve", methods=["POST"])
def approve():
    if session.get("role") != "doctor":
        return jsonify({"error": "Doctor login required"}), 403
    data = request.get_json()
    patient_id = data.get("patient_id")
    summary = data.get("summary", "")
    reply = data.get("reply", "")
    con = db()
    con.execute("UPDATE patients SET summary=?, status='doctor_approved' WHERE id=?",
                (summary, patient_id))
    con.execute(
        "INSERT INTO messages(patient_id,sender,text,approved,created_at) VALUES(?,?,?,?,?)",
        (patient_id, "doctor", reply, 1, datetime.datetime.now().isoformat()))
    con.commit()
    con.close()
    return jsonify({"status": "approved", "message": "Doctor-approved summary saved"})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password", "")
    pw = hashlib.sha256(password.encode()).hexdigest()
    con = db()
    user = con.execute(
        "SELECT * FROM users WHERE username=? AND password_hash=?", (username, pw)).fetchone()
    con.close()
    if user:
        session["username"] = user["username"]
        session["role"] = user["role"]
        return jsonify({"status": "ok", "role": user["role"]})
    return jsonify({"error": "Invalid login"}), 401

@app.route("/api/consent", methods=["POST"])
def consent():
    data = request.get_json()
    con = db()
    con.execute("INSERT INTO consents(username,consent,created_at) VALUES(?,?,?)",
                (data.get("username", "guest"), 1 if data.get("consent") else 0,
                 datetime.datetime.now().isoformat()))
    con.commit()
    con.close()
    return jsonify({"status": "consent_recorded"})

@app.route("/api/delete", methods=["POST"])
def delete_data():
    con = db()
    con.execute("DELETE FROM patients")
    con.execute("DELETE FROM messages")
    con.execute("DELETE FROM sync_queue")
    con.commit()
    con.close()
    return jsonify({"status": "local_data_deleted"})

@app.route("/api/ocr", methods=["POST"])
def ocr():
    try:
        import pytesseract
        from PIL import Image
        import io
        file = request.files["file"]
        image = Image.open(io.BytesIO(file.read()))
        text = pytesseract.image_to_string(image)
        return jsonify({"ocr_text": text.strip()})
    except Exception as e:
        return jsonify({"error": f"OCR unavailable: {str(e)}"}), 500

@app.route("/api/sync", methods=["POST"])
def sync():
    data = request.get_json()
    payload = json.dumps(data)
    con = db()
    con.execute("INSERT INTO sync_queue(payload_enc,synced,created_at) VALUES(?,0,?)",
                (enc(payload), datetime.datetime.now().isoformat()))
    con.commit()
    con.close()
    return jsonify({"status": "queued_encrypted_locally"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
