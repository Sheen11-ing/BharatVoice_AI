import os
import json
import base64
import sqlite3
import time
import uuid
from datetime import datetime
from functools import wraps

from flask import Flask, request, jsonify, render_template, session, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from cryptography.fernet import Fernet
from langdetect import detect
from deep_translator import GoogleTranslator
import pytesseract
from PIL import Image

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "bharatvoice-dev-secret")

DB_PATH = "data/bharatvoice.db"
KEY_PATH = "data/secret.key"
os.makedirs("data", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

if not os.path.exists(KEY_PATH):
    with open(KEY_PATH, "wb") as f:
        f.write(Fernet.generate_key())

with open(KEY_PATH, "rb") as f:
    cipher = Fernet(f.read())

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

LANGUAGES = {
    "Assamese": ["Assam"],
    "Bengali": ["West Bengal", "Tripura"],
    "Bodo": ["Assam"],
    "Dogri": ["Jammu & Kashmir"],
    "Gujarati": ["Gujarat"],
    "Hindi": ["Delhi", "Uttar Pradesh", "Bihar", "Madhya Pradesh", "Rajasthan", "Haryana"],
    "Kannada": ["Karnataka"],
    "Kashmiri": ["Jammu & Kashmir"],
    "Konkani": ["Goa"],
    "Maithili": ["Bihar"],
    "Malayalam": ["Kerala", "Lakshadweep"],
    "Manipuri": ["Manipur"],
    "Marathi": ["Maharashtra", "Goa"],
    "Nepali": ["Sikkim", "West Bengal"],
    "Odia": ["Odisha"],
    "Punjabi": ["Punjab"],
    "Sanskrit": ["Multiple states"],
    "Santali": ["Jharkhand", "Odisha", "West Bengal"],
    "Sindhi": ["Multiple states"],
    "Tamil": ["Tamil Nadu", "Puducherry"],
    "Telugu": ["Andhra Pradesh", "Telangana"],
    "Urdu": ["Jammu & Kashmir", "Telangana", "Uttar Pradesh"],
    "English": ["Pan-India"]
}

PHRASEBOOK = {
    "I have stomach pain.": {
        "gu": "મને પેટમાં દુખાવો છે.",
        "hi": "मुझे पेट में दर्द है।",
        "bn": "আমার পেটে ব্যথা আছে।",
        "ta": "எனக்கு வயிற்று வலி உள்ளது.",
        "te": "నాకు కడుపులో నొప్పి ఉంది.",
        "mr": "मला पोटदुखी आहे.",
        "kn": "ನನಗೆ ಹೊಟ್ಟೆ ನೋವು ಇದೆ.",
        "ml": "എനിക്ക് വയറുവേദനയുണ്ട്.",
        "pa": "ਮੈਨੂੰ ਪੇਟ ਵਿੱਚ ਦਰਦ ਹੈ।",
        "or": "ମୋର ପେଟରେ ଯନ୍ତ୍ରଣା ଅଛି।"
    },
    "I have fever.": {
        "gu": "મને તાવ છે.",
        "hi": "मुझे बुखार है।",
        "bn": "আমার জ্বর আছে।",
        "ta": "எனக்கு காய்ச்சல் உள்ளது.",
        "te": "నాకు జ్వరం ఉంది.",
        "mr": "मला ताप आहे.",
        "kn": "ನನಗೆ ಜ್ವರ ಇದೆ.",
        "ml": "എനിക്ക് പനിയുണ്ട്.",
        "pa": "ਮੈਨੂੰ ਬੁਖ਼ਾਰ ਹੈ।",
        "or": "ମୋର ଜ୍ୱର ଅଛି।"
    },
    "I have chest pain.": {
        "gu": "મને છાતીમાં દુખાવો છે.",
        "hi": "मुझे सीने में दर्द है।",
        "bn": "আমার বুকে ব্যথা আছে।",
        "ta": "எனக்கு நெஞ்சில் வலி உள்ளது.",
        "te": "నాకు ఛాతీలో నొప్పి ఉంది.",
        "mr": "मला छातीत दुखते आहे.",
        "kn": "ನನಗೆ ಎದೆ ನೋವು ಇದೆ.",
        "ml": "എനിക്ക് നെഞ്ചുവേദനയുണ്ട്.",
        "pa": "ਮੈਨੂੰ ਛਾਤੀ ਵਿੱਚ ਦਰਦ ਹੈ।",
        "or": "ମୋର ଛାତିରେ ଯନ୍ତ୍ରଣା ଅଛି।"
    },
    "I need a doctor.": {
        "gu": "મને ડૉક્ટરની જરૂર છે.",
        "hi": "मुझे डॉक्टर की ज़रूरत है।",
        "bn": "আমার একজন ডাক্তার দরকার।",
        "ta": "எனக்கு ஒரு மருத்துவர் தேவை.",
        "te": "నాకు వైద్యుడు కావాలి.",
        "mr": "मला डॉक्टरची गरज आहे.",
        "kn": "ನನಗೆ ವೈದ್ಯರ ಅಗತ್ಯವಿದೆ.",
        "ml": "എനിക്ക് ഒരു ഡോക്ടറെ വേണം.",
        "pa": "ਮੈਨੂੰ ਡਾਕਟਰ ਦੀ ਲੋੜ ਹੈ।",
        "or": "ମୋର ଡାକ୍ତର ଦରକାର।"
    }
}

EMERGENCY_WORDS = [
    "chest pain", "breathing", "breathless", "unconscious", "bleeding",
    "severe", "emergency", "stroke", "fainting", "suicide", "accident",
    "છાતીમાં દુખાવો", "શ્વાસ", "રક્તસ્રાવ", "बेहोश", "सांस", "खून"
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        password_hash TEXT,
        role TEXT,
        preferred_language TEXT,
        consent INTEGER DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS records (
        id TEXT PRIMARY KEY,
        patient_id TEXT,
        doctor_id TEXT,
        original_text TEXT,
        detected_language TEXT,
        english_text TEXT,
        summary TEXT,
        doctor_note TEXT,
        status TEXT,
        consent INTEGER,
        encrypted_payload TEXT,
        sync_status TEXT,
        created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS sync_queue (
        id TEXT PRIMARY KEY,
        record_id TEXT,
        action TEXT,
        created_at TEXT
    );
    CREATE TABLE IF NOT EXISTS audit_log (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        action TEXT,
        created_at TEXT
    );
    """)
    conn.commit()
    conn.close()

init_db()

class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.email = row["email"]
        self.role = row["role"]
        self.preferred_language = row["preferred_language"]
        self.consent = row["consent"]

@login_manager.user_loader
def load_user(user_id):
    conn = db()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return User(row) if row else None

def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify({"error": "Login required"}), 401
            if current_user.role not in roles:
                return jsonify({"error": "Access denied"}), 403
            return fn(*args, **kwargs)
        return inner
    return wrapper

def encrypt_json(data):
    return cipher.encrypt(json.dumps(data).encode()).decode()

def decrypt_json(value):
    return json.loads(cipher.decrypt(value.encode()).decode())

def detect_language_code(text):
    try:
        lang = detect(text)
    except Exception:
        lang = "en"
    mapping = {"gu": "gu", "hi": "hi", "bn": "bn", "ta": "ta", "te": "te",
               "mr": "mr", "kn": "kn", "ml": "ml", "pa": "pa", "or": "or", "en": "en"}
    return mapping.get(lang, "en")

def translate_text(text, target="en"):
    try:
        return GoogleTranslator(source="auto", target=target).translate(text)
    except Exception:
        return "Translation unavailable offline. Original text saved securely."

def check_emergency(text):
    lower = text.lower()
    return any(word in lower for word in EMERGENCY_WORDS)

def generate_followups(text):
    t = text.lower()
    questions = []
    if "pain" in t or "દુખાવો" in text or "दर्द" in text:
        questions.append("Where is the pain and when did it start?")
    if "fever" in t or "તાવ" in text or "बुखार" in text:
        questions.append("What is your temperature and since when?")
    if not questions:
        questions.append("Please describe your main symptom and when it started.")
    questions.append("Do you have any allergy or ongoing medicine?")
    return questions[:2]

def create_user(name, email, password, role, language):
    conn = db()
    user_id = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO users VALUES (?,?,?,?,?,?,?)",
        (user_id, name, email, generate_password_hash(password), role, language, 0)
    )
    conn.commit()
    conn.close()
    return user_id

@app.route("/")
def index():
    return render_template("index.html", languages=LANGUAGES, phrasebook=PHRASEBOOK)

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    try:
        user_id = create_user(
            data["name"], data["email"], data["password"],
            data.get("role", "patient"), data.get("language", "English")
        )
        return jsonify({"ok": True, "user_id": user_id})
    except Exception:
        return jsonify({"error": "Email already exists"}), 400

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    data = request.get_json()
    conn = db()
    row = conn.execute("SELECT * FROM users WHERE email=?", (data["email"],)).fetchone()
    conn.close()
    if row and check_password_hash(row["password_hash"], data["password"]):
        login_user(User(row))
        return jsonify({"ok": True, "role": row["role"]})
    return jsonify({"error": "Invalid credentials"}), 401

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return jsonify({"ok": True})

@app.route("/api/translate", methods=["POST"])
@login_required
def api_translate():
    start = time.time()
    data = request.get_json()
    text = data.get("text", "").strip()
    target = data.get("target", "en")
    if not text:
        return jsonify({"error": "No text provided"}), 400

    source = detect_language_code(text)
    translated = translate_text(text, target)
    emergency = check_emergency(text)
    latency = round((time.time() - start) * 1000, 2)

    return jsonify({
        "original": text,
        "detected_language": source,
        "translation": translated,
        "emergency": emergency,
        "latency_ms": latency,
        "confidence": "medium",
        "followups": generate_followups(text)
    })

@app.route("/api/records", methods=["POST"])
@login_required
@role_required("patient", "doctor", "admin")
def save_record():
    data = request.get_json()
    record_id = str(uuid.uuid4())
    encrypted = encrypt_json({
        "original": data.get("original"),
        "translation": data.get("translation"),
        "summary": data.get("summary"),
        "consent": data.get("consent", False)
    })

    conn = db()
    conn.execute(
        """INSERT INTO records
        (id, patient_id, doctor_id, original_text, detected_language, english_text,
         summary, doctor_note, status, consent, encrypted_payload, sync_status, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            record_id, current_user.id, None,
            data.get("original"), data.get("detected_language"),
            data.get("translation"), data.get("summary", ""),
            "", "unconfirmed", int(data.get("consent", False)),
            encrypted, "queued", datetime.utcnow().isoformat()
        )
    )
    conn.execute(
        "INSERT INTO sync_queue VALUES (?,?,?,?)",
        (str(uuid.uuid4()), record_id, "create", datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "record_id": record_id})

@app.route("/api/records", methods=["GET"])
@login_required
def get_records():
    conn = db()
    if current_user.role == "patient":
        rows = conn.execute("SELECT * FROM records WHERE patient_id=?", (current_user.id,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM records ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/records/<record_id>/review", methods=["POST"])
@login_required
@role_required("doctor", "admin")
def review_record(record_id):
    data = request.get_json()
    conn = db()
    conn.execute(
        "UPDATE records SET doctor_note=?, status=? WHERE id=?",
        (data.get("note", ""), data.get("status", "approved"), record_id)
    )
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

@app.route("/api/ocr", methods=["POST"])
@login_required
def ocr():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["file"]
    path = os.path.join("uploads", file.filename)
    file.save(path)
    try:
        text = pytesseract.image_to_string(Image.open(path))
        return jsonify({"text": text.strip(), "language": "en"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/sync", methods=["POST"])
@login_required
def sync():
    conn = db()
    rows = conn.execute("SELECT * FROM sync_queue").fetchall()
    for row in rows:
        conn.execute("UPDATE records SET sync_status='synced' WHERE id=?", (row["record_id"],))
        conn.execute("DELETE FROM sync_queue WHERE id=?", (row["id"],))
    conn.commit()
    conn.close()
    return jsonify({"ok": True, "synced": len(rows)})

@app.route("/api/delete-data", methods=["POST"])
@login_required
def delete_data():
    conn = db()
    if current_user.role == "patient":
        conn.execute("DELETE FROM records WHERE patient_id=?", (current_user.id,))
    else:
        conn.execute("DELETE FROM records")
    conn.execute("DELETE FROM sync_queue")
    conn.commit()
    conn.close()
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
