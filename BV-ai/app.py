import json
import os
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from contextlib import contextmanager
from functools import wraps
from pathlib import Path

from cryptography.fernet import Fernet
from deep_translator import GoogleTranslator
from flask import Flask, jsonify, render_template, request
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from langdetect import detect
from PIL import Image
import pytesseract
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "bharatvoice.db"

def load_or_create_secret(path: Path) -> bytes:
    if not path.exists():
        path.write_bytes(Fernet.generate_key())
    return path.read_bytes()

app = Flask(__name__, template_folder="templates")
secret_path = DATA_DIR / "flask_secret.key"
app.secret_key = os.environ.get("SECRET_KEY") or load_or_create_secret(secret_path).decode()
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    MAX_CONTENT_LENGTH=8 * 1024 * 1024,
)
cipher = Fernet(load_or_create_secret(DATA_DIR / "fernet.key"))

login_manager = LoginManager()
login_manager.login_view = "index"
login_manager.init_app(app)

LANGUAGES = {
    "Assamese": ["Assam"], "Bengali": ["West Bengal", "Tripura"],
    "Bodo": ["Assam"], "Dogri": ["Jammu & Kashmir"],
    "Gujarati": ["Gujarat"], "Hindi": ["Delhi", "Uttar Pradesh", "Bihar", "Madhya Pradesh", "Rajasthan", "Haryana"],
    "Kannada": ["Karnataka"], "Kashmiri": ["Jammu & Kashmir"],
    "Konkani": ["Goa"], "Maithili": ["Bihar"],
    "Malayalam": ["Kerala", "Lakshadweep"], "Manipuri": ["Manipur"],
    "Marathi": ["Maharashtra", "Goa"], "Nepali": ["Sikkim", "West Bengal"],
    "Odia": ["Odisha"], "Punjabi": ["Punjab"], "Sanskrit": ["Multiple states"],
    "Santali": ["Jharkhand", "Odisha", "West Bengal"], "Sindhi": ["Multiple states"],
    "Tamil": ["Tamil Nadu", "Puducherry"], "Telugu": ["Andhra Pradesh", "Telangana"],
    "Urdu": ["Jammu & Kashmir", "Telangana", "Uttar Pradesh"], "English": ["Pan-India"]
}
LANGUAGE_CODES = {"gu":"Gujarati","hi":"Hindi","en":"English","bn":"Bengali","ta":"Tamil","te":"Telugu","mr":"Marathi","kn":"Kannada","ml":"Malayalam","pa":"Punjabi","or":"Odia"}
EMERGENCY_WORDS = ["chest pain","difficulty breathing","breathless","unconscious","severe bleeding","emergency","stroke","fainting","છાતીમાં દુખાવો","શ્વાસ લેવામાં તકલીફ","सीने में दर्द","सांस लेने में तकलीफ"]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@contextmanager
def db_connection():
    conn = get_db()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with db_connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'patient',
            preferred_language TEXT DEFAULT 'English'
        );
        CREATE TABLE IF NOT EXISTS records (
            id TEXT PRIMARY KEY, patient_id TEXT NOT NULL, encrypted_payload TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'unconfirmed', doctor_note TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );
        """)
        # Optional demo doctor account. Set both environment variables; never hard-code credentials.
        doctor_email = os.environ.get("BOOTSTRAP_DOCTOR_EMAIL", "").strip().lower()
        doctor_password = os.environ.get("BOOTSTRAP_DOCTOR_PASSWORD", "")
        if doctor_email and doctor_password:
            existing = conn.execute("SELECT id FROM users WHERE email=?", (doctor_email,)).fetchone()
            if not existing:
                conn.execute(
                    "INSERT INTO users (id,name,email,password_hash,role,preferred_language) VALUES (?,?,?,?,?,?)",
                    (str(uuid.uuid4()), os.environ.get("BOOTSTRAP_DOCTOR_NAME", "Demo Doctor"),
                     doctor_email, generate_password_hash(doctor_password), "doctor", "English")
                )
init_db()

class User(UserMixin):
    def __init__(self, row):
        self.id = row["id"]
        self.name = row["name"]
        self.email = row["email"]
        self.role = row["role"]
        self.preferred_language = row["preferred_language"]

@login_manager.user_loader
def load_user(user_id):
    with db_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return User(row) if row else None

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return jsonify(error="Please log in first."), 401
            if current_user.role not in roles:
                return jsonify(error="You do not have permission for this action."), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorator

def payload():
    return request.get_json(silent=True) or {}

def detect_language_code(text):
    try:
        return detect(text)
    except Exception:
        return "unknown"

def translate_text(text, target):
    try:
        return GoogleTranslator(source="auto", target=target).translate(text)
    except Exception:
        return None

def emergency_flag(text):
    text_lower = text.lower()
    return any(term in text_lower for term in EMERGENCY_WORDS)

def followup_questions(text):
    t = text.lower()
    questions = []
    if any(w in t for w in ["pain", "દુખાવો", "दर्द"]):
        questions.append("Where is the pain, and when did it start?")
    if any(w in t for w in ["fever", "તાવ", "बुखार"]):
        questions.append("When did the fever begin?")
    if not questions:
        questions.append("What is your main concern, and when did it begin?")
    questions.append("Do you have any allergies or current medicines?")
    return questions[:2]

@app.get("/")
def index():
    return render_template("index.html", languages=LANGUAGES, language_codes=LANGUAGE_CODES)

@app.post("/register")
def register():
    data = payload()
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    # Public self-registration is patient-only; doctor accounts must be provisioned by the project owner.
    if not name or len(name) > 100 or "@" not in email or len(password) < 8:
        return jsonify(error="Enter a name, valid email and password with at least 8 characters."), 400
    user_id = str(uuid.uuid4())
    try:
        with db_connection() as conn:
            conn.execute(
                "INSERT INTO users (id,name,email,password_hash,role,preferred_language) VALUES (?,?,?,?,?,?)",
                (user_id, name, email, generate_password_hash(password), "patient", str(data.get("language","English")))
            )
        return jsonify(ok=True, message="Account created. You can now log in.")
    except sqlite3.IntegrityError:
        return jsonify(error="An account with this email already exists."), 409

@app.post("/login")
def login():
    data = payload()
    with db_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email=?", (str(data.get("email","")).strip().lower(),)).fetchone()
    if row and check_password_hash(row["password_hash"], str(data.get("password",""))):
        login_user(User(row), remember=False)
        return jsonify(ok=True, name=row["name"], role=row["role"])
    return jsonify(error="Invalid email or password."), 401

@app.post("/logout")
@login_required
def logout():
    logout_user()
    return jsonify(ok=True)

@app.get("/api/me")
@login_required
def me():
    return jsonify(name=current_user.name, role=current_user.role)

@app.post("/api/translate")
@login_required
def api_translate():
    started = time.perf_counter()
    data = payload()
    text = str(data.get("text","")).strip()
    target = str(data.get("target","en")).strip()
    if not text:
        return jsonify(error="Please enter or record some text."), 400
    if len(text) > 5000:
        return jsonify(error="Text is too long (maximum 5,000 characters)."), 400
    if target not in set(LANGUAGE_CODES) | {"en"}:
        return jsonify(error="Unsupported target language."), 400
    detected = detect_language_code(text)
    translated = translate_text(text, target)
    if translated is None:
        return jsonify(error="Translation service is unavailable. Check your internet connection and try again.", detected_language=detected), 503
    return jsonify(
        original=text, detected_language=detected, translation=translated,
        emergency=emergency_flag(text), latency_ms=round((time.perf_counter()-started)*1000,2),
        followups=followup_questions(text),
        disclaimer="Communication aid only. A qualified clinician must verify all information."
    )

@app.post("/api/records")
@login_required
def save_record():
    data = payload()
    if data.get("consent") is not True:
        return jsonify(error="Please provide consent before saving this demo record."), 400
    original = str(data.get("original","")).strip()
    translation = str(data.get("translation","")).strip()
    if not original or not translation:
        return jsonify(error="Translate a patient statement before saving."), 400
    record_id = str(uuid.uuid4())
    encrypted = cipher.encrypt(json.dumps({
        "original": original[:5000], "translation": translation[:5000],
        "detected_language": str(data.get("detected_language","unknown")),
        "summary": str(data.get("summary",""))[:5000]
    }).encode()).decode()
    with db_connection() as conn:
        conn.execute(
            "INSERT INTO records (id,patient_id,encrypted_payload,status,created_at) VALUES (?,?,?,?,?)",
            (record_id,current_user.id,encrypted,"unconfirmed",datetime.now(timezone.utc).isoformat())
        )
    return jsonify(ok=True,record_id=record_id,status="unconfirmed")

@app.get("/api/records")
@login_required
def get_records():
    with db_connection() as conn:
        if current_user.role == "doctor":
            rows = conn.execute("SELECT * FROM records ORDER BY created_at DESC LIMIT 100").fetchall()
        else:
            rows = conn.execute("SELECT * FROM records WHERE patient_id=? ORDER BY created_at DESC", (current_user.id,)).fetchall()
    output=[]
    for row in rows:
        try:
            details=json.loads(cipher.decrypt(row["encrypted_payload"].encode()).decode())
        except Exception:
            details={"original":"[Unable to decrypt]","translation":""}
        output.append({
            "id":row["id"],"original":details.get("original",""),
            "translation":details.get("translation",""),"status":row["status"],
            "doctor_note":row["doctor_note"],"created_at":row["created_at"]
        })
    return jsonify(output)

@app.post("/api/records/<record_id>/review")
@login_required
@role_required("doctor")
def review_record(record_id):
    data=payload()
    status=str(data.get("status","reviewed"))
    if status not in {"reviewed","needs_clarification"}:
        return jsonify(error="Invalid review status."),400
    with db_connection() as conn:
        cur=conn.execute("UPDATE records SET doctor_note=?,status=? WHERE id=?",
                         (str(data.get("note",""))[:2000],status,record_id))
    if cur.rowcount == 0:
        return jsonify(error="Record not found."),404
    return jsonify(ok=True)

@app.post("/api/ocr")
@login_required
def ocr():
    upload=request.files.get("file")
    if not upload or not upload.filename:
        return jsonify(error="Choose an image first."),400
    if not upload.mimetype or not upload.mimetype.startswith("image/"):
        return jsonify(error="Only image uploads are accepted."),400
    try:
        image=Image.open(upload.stream)
        image.verify()
        upload.stream.seek(0)
        image=Image.open(upload.stream).convert("RGB")
        text=pytesseract.image_to_string(image).strip()
        return jsonify(text=text, message="OCR extracts text only; verify it against the original image.")
    except Exception:
        return jsonify(error="Could not read this image. Check that it is a valid image and Tesseract is installed."),400

@app.post("/api/delete-data")
@login_required
def delete_data():
    with db_connection() as conn:
        conn.execute("DELETE FROM records WHERE patient_id=?",(current_user.id,))
    return jsonify(ok=True,message="Your records have been deleted.")

@app.get("/health")
def health():
    return jsonify(status="ok",service="BharatVoice AI")

@app.errorhandler(413)
def too_large(_error):
    return jsonify(error="Upload too large. Maximum request size is 8 MB."),413

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT","5000")),debug=False)
