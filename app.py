import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Flask, jsonify, g, render_template, request
from flask_mail import Mail, Message
from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

app = Flask(__name__, template_folder="template", static_folder="static")

# ----------------------------
# Config (set these in env vars for real deployment)
# ----------------------------
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-change-me")
app.config["JWT_EXPIRES_MINUTES"] = int(os.getenv("JWT_EXPIRES_MINUTES", "120"))

# Flask-Mail config (example: Gmail SMTP)
app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.gmail.com")
app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", "587"))
app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "true").lower() == "true"
app.config["MAIL_USE_SSL"] = os.getenv("MAIL_USE_SSL", "false").lower() == "true"
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME", "")
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD", "")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER", app.config["MAIL_USERNAME"])

mail = Mail(app)
DB_PATH = os.path.join(os.path.dirname(__file__), "lync.db")


# ----------------------------
# DB helpers
# ----------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            experience TEXT DEFAULT '',
            college TEXT DEFAULT '',
            grad_year TEXT DEFAULT '',
            qualification TEXT DEFAULT '',
            stack TEXT DEFAULT '',
            hackathons TEXT DEFAULT '',
            banner_preset TEXT DEFAULT '',
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    db.commit()


@app.before_request
def ensure_db():
    init_db()


# ----------------------------
# JWT helpers
# ----------------------------
def create_token(user_id: int, email: str):
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=app.config["JWT_EXPIRES_MINUTES"])
    payload = {
        "sub": str(user_id),
        "email": email,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp())
    }
    return jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"success": False, "message": "Missing Bearer token"}), 401

        token = auth_header.split(" ", 1)[1].strip()
        if not token:
            return jsonify({"success": False, "message": "Empty token"}), 401

        try:
            payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            user_id = int(payload["sub"])
            user_email = payload["email"]
            g.user_id = user_id
            g.user_email = user_email
        except jwt.ExpiredSignatureError:
            return jsonify({"success": False, "message": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"success": False, "message": "Invalid token"}), 401

        return fn(*args, **kwargs)
    return wrapper


# ----------------------------
# Page routes
# ----------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/auth.html")
def auth():
    return render_template("auth.html")


@app.route("/profile.html")
def profile():
    return render_template("profile.html")


@app.route("/feed.html")
def feed():
    return render_template("feed.html")


# ----------------------------
# API routes: Auth
# ----------------------------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not full_name or not email or not password:
        return jsonify({"success": False, "message": "full_name, email, password are required"}), 400

    if len(password) < 6:
        return jsonify({"success": False, "message": "Password must be at least 6 characters"}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        return jsonify({"success": False, "message": "Email already registered"}), 409

    password_hash = generate_password_hash(password)
    now_iso = datetime.now(timezone.utc).isoformat()

    cur = db.execute(
        "INSERT INTO users (full_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (full_name, email, password_hash, now_iso)
    )
    user_id = cur.lastrowid

    db.execute(
        "INSERT INTO profiles (user_id, updated_at) VALUES (?, ?)",
        (user_id, now_iso)
    )
    db.commit()

    # Send welcome email (do not fail registration if mail fails)
    try:
        if app.config["MAIL_USERNAME"] and app.config["MAIL_PASSWORD"]:
            msg = Message(
                subject="Welcome to LYNC - Your account is ready",
                recipients=[email],
                body=(
                    f"Hi {full_name},\n\n"
                    "Welcome to LYNC.\n\n"
                    "Your account has been created successfully, and you can now log in to:\n"
                    "- Discover hackathon teams\n"
                    "- Build your profile\n"
                    "- Connect with collaborators\n\n"
                    "If you did not create this account, please ignore this email.\n\n"
                    "Best regards,\n"
                    "Team LYNC"
                )
            )
            mail.send(msg)
        else:
            print("MAIL SKIPPED: MAIL_USERNAME or MAIL_PASSWORD is empty.")
    except Exception as e:
        print(f"MAIL ERROR: {e}")

    token = create_token(user_id, email)

    return jsonify({
        "success": True,
        "message": "Registration successful",
        "token": token,
        "user": {"id": user_id, "full_name": full_name, "email": email}
    }), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"success": False, "message": "email and password are required"}), 400

    db = get_db()
    user = db.execute(
        "SELECT id, full_name, email, password_hash FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"success": False, "message": "Invalid email or password"}), 401

    token = create_token(user["id"], user["email"])

    return jsonify({
        "success": True,
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"]
        }
    })


@app.route("/api/me", methods=["GET"])
@token_required
def me():
    db = get_db()
    user = db.execute(
        "SELECT id, full_name, email, created_at FROM users WHERE id = ?",
        (g.user_id,)
    ).fetchone()
    if not user:
        return jsonify({"success": False, "message": "User not found"}), 404

    return jsonify({
        "success": True,
        "user": dict(user)
    })


# ----------------------------
# API routes: Profile
# ----------------------------
@app.route("/api/profile/me", methods=["GET"])
@token_required
def get_profile():
    db = get_db()
    profile = db.execute("""
        SELECT p.user_id, u.full_name as name, p.experience, p.college, p.grad_year,
               p.qualification, p.stack, p.hackathons, p.banner_preset, p.updated_at
        FROM profiles p
        JOIN users u ON u.id = p.user_id
        WHERE p.user_id = ?
    """, (g.user_id,)).fetchone()

    if not profile:
        return jsonify({"success": False, "message": "Profile not found"}), 404

    return jsonify({"success": True, "profile": dict(profile)})


@app.route("/api/profile/save", methods=["POST"])
@token_required
def save_profile():
    data = request.get_json(silent=True) or {}

    name = (data.get("name") or "").strip()
    experience = (data.get("experience") or "").strip()
    college = (data.get("college") or "").strip()
    year = (data.get("year") or "").strip()
    qualification = (data.get("qualification") or "").strip()
    stack = (data.get("stack") or "").strip()
    hackathons = (data.get("hackathons") or "").strip()
    banner_preset = (data.get("bannerPreset") or "").strip()
    now_iso = datetime.now(timezone.utc).isoformat()

    db = get_db()

    if name:
        db.execute("UPDATE users SET full_name = ? WHERE id = ?", (name, g.user_id))

    db.execute("""
        UPDATE profiles
        SET experience = ?, college = ?, grad_year = ?, qualification = ?,
            stack = ?, hackathons = ?, banner_preset = ?, updated_at = ?
        WHERE user_id = ?
    """, (
        experience, college, year, qualification,
        stack, hackathons, banner_preset, now_iso, g.user_id
    ))
    db.commit()

    return jsonify({"success": True, "message": "Profile saved"})


if __name__ == "__main__":
    app.run(debug=True)
