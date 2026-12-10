"""Small local server for Luntiang Basket account auth and out-of-band email OTP."""
import hashlib
import hmac
import json
import os
import re
import secrets
import smtplib
import sqlite3
import time
from urllib.parse import urlsplit
from email.message import EmailMessage
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "luntiang_basket.sqlite3"
OTP_TTL = 300
SESSIONS = {}
PENDING = {}


def load_env_file():
    env_path = ROOT / ".env"
    if not env_path.exists(): return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        key,value=line.split("=",1)
        os.environ.setdefault(key.strip(),value.strip().strip('"').strip("'"))


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def password_hash(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    return salt.hex(), hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000).hex()


def initialize():
    with db() as con:
        con.execute("CREATE TABLE IF NOT EXISTS accounts (email TEXT PRIMARY KEY, name TEXT NOT NULL, phone TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user', salt TEXT NOT NULL, password_hash TEXT NOT NULL)")
        email = os.getenv("LB_ADMIN_EMAIL", "").strip().lower()
        password = os.getenv("LB_ADMIN_PASSWORD", "")
        if email and password and not con.execute("SELECT 1 FROM accounts WHERE email=?", (email,)).fetchone():
            salt, digest = password_hash(password)
            con.execute("INSERT INTO accounts(email,name,phone,role,salt,password_hash) VALUES(?,?,?,?,?,?)", (email, "Store Administrator", "", "admin", salt, digest))


def mail_otp(recipient, code):
    sender = os.getenv("LB_GMAIL_ADDRESS", "").strip()
    app_password = os.getenv("LB_GMAIL_APP_PASSWORD", "").replace(" ", "")
    if not sender or not app_password:
        raise RuntimeError("Email OTP is not configured. Set LB_GMAIL_ADDRESS and LB_GMAIL_APP_PASSWORD in the server environment.")
    msg = EmailMessage()
    msg["Subject"] = "Luntiang Basket sign-in verification code"
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(f"Your Luntiang Basket verification code is {code}. It expires in 5 minutes. Retrieve it from your email on a separate device; do not open webmail on this login device.")
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(sender, app_password)
        smtp.send_message(msg)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, fmt, *args):
        # Never log request bodies, OTPs, or passwords.
        super().log_message(fmt, *args)

    def json(self, status, data, cookie=None):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(raw)

    def body(self):
        n = min(int(self.headers.get("Content-Length", "0")), 16384)
        return json.loads(self.rfile.read(n) or b"{}")

    def session(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        morsel = cookie.get("lb_session")
        saved = SESSIONS.get(morsel.value) if morsel else None
        if not saved: return None
        with db() as con: current = con.execute("SELECT email,name,role FROM accounts WHERE email=?", (saved["email"],)).fetchone()
        return dict(current) if current else None

    def do_POST(self):
        try:
            data = self.body()
            if self.path == "/api/signup":
                email = str(data.get("email", "")).strip().lower()
                name = str(data.get("name", "")).strip()[:80]
                phone = str(data.get("phone", "")).strip()[:24]
                password = str(data.get("password", ""))
                if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[A-Za-z]{2,}", email): return self.json(400, {"error":"Enter a valid email address."})
                if not name or not re.fullmatch(r"\+?[0-9() .-]{7,24}", phone): return self.json(400, {"error":"Enter your name and a valid phone number."})
                if len(password) < 12: return self.json(400, {"error":"Use a password of at least 12 characters."})
                salt, digest = password_hash(password)
                with db() as con:
                    con.execute("INSERT INTO accounts(email,name,phone,role,salt,password_hash) VALUES(?,?,?,?,?,?)", (email,name,phone,"user",salt,digest))
                return self.json(200, {"ok":True})
            if self.path in ("/api/login", "/api/admin/login"):
                admin_portal = self.path == "/api/admin/login"
                email = str(data.get("email", "")).strip().lower()
                password = str(data.get("password", ""))
                with db() as con: user = con.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()
                if not user or not hmac.compare_digest(password_hash(password, bytes.fromhex(user["salt"]))[1], user["password_hash"]):
                    return self.json(401, {"error":"Email or password is incorrect."})
                if (user["role"] == "admin") != admin_portal:
                    message = "Use the administrator sign-in page." if user["role"] == "admin" else "This account is not an administrator."
                    return self.json(403, {"error":message})
                code = f"{secrets.randbelow(900000)+100000}"
                try: mail_otp(email, code)
                except Exception as ex: return self.json(503, {"error":str(ex)})
                challenge = secrets.token_urlsafe(32)
                PENDING[challenge] = {"email":email,"code":code,"expires":time.time()+OTP_TTL,"attempts":0}
                return self.json(200, {"challenge":challenge,"message":"OTP sent to your email. Please check your Inbox."})
            if self.path == "/api/verify-otp":
                challenge = str(data.get("challenge", "")); p = PENDING.get(challenge)
                if not p or p["expires"] < time.time():
                    PENDING.pop(challenge, None); return self.json(400, {"error":"Code expired. Please log in again."})
                p["attempts"] += 1
                if p["attempts"] > 5:
                    PENDING.pop(challenge, None); return self.json(429, {"error":"Too many attempts. Please log in again."})
                if not hmac.compare_digest(str(data.get("code", "")).strip(), p["code"]): return self.json(400, {"error":"Wrong code, please try again."})
                with db() as con: user = con.execute("SELECT email,name,role FROM accounts WHERE email=?", (p["email"],)).fetchone()
                PENDING.pop(challenge, None); token = secrets.token_urlsafe(32); SESSIONS[token] = dict(user)
                return self.json(200, {"user":dict(user)}, f"lb_session={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800")
            if self.path == "/api/logout":
                cookie=SimpleCookie(self.headers.get("Cookie", "")); m=cookie.get("lb_session")
                if m: SESSIONS.pop(m.value, None)
                return self.json(200,{"ok":True},"lb_session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0")
            if self.path == "/api/admin/role":
                actor=self.session()
                if not actor or actor["role"] != "admin": return self.json(403,{"error":"Administrator access required."})
                email=str(data.get("email","")).strip().lower(); role=data.get("role")
                if role not in ("user","admin"): return self.json(400,{"error":"Choose user or admin."})
                with db() as con: cur=con.execute("UPDATE accounts SET role=? WHERE email=?",(role,email))
                if not cur.rowcount: return self.json(404,{"error":"Account not found."})
                return self.json(200,{"ok":True})
            return self.json(404,{"error":"Not found."})
        except sqlite3.IntegrityError: return self.json(409,{"error":"An account with this email already exists."})
        except Exception: return self.json(400,{"error":"Request could not be processed."})

    def do_GET(self):
        path=urlsplit(self.path).path
        if path == "/api/session":
            user=self.session()
            return self.json(200,{"user":user})
        if path == "/api/admin/users":
            user=self.session()
            if not user or user["role"] != "admin": return self.json(403,{"error":"Administrator access required."})
            with db() as con: rows=con.execute("SELECT email,name,phone,role FROM accounts ORDER BY email").fetchall()
            return self.json(200,{"users":[dict(r) for r in rows]})
        if path in ("/admin", "/admin.html"):
            user=self.session()
            if not user or user["role"] != "admin":
                self.send_response(302); self.send_header("Location", "/admin-login.html"); self.end_headers(); return
            self.path = "/admin.html"
        elif path == "/admin-login.html":
            user=self.session()
            if user and user["role"] == "admin":
                self.send_response(302); self.send_header("Location", "/admin"); self.end_headers(); return
        elif path not in ("/", "/index.html", "/login.html", "/shop.html", "/privacy.html", "/style.css", "/preview-guard.js"):
            return self.json(404,{"error":"Not found."})
        return super().do_GET()


if __name__ == "__main__":
    load_env_file()
    initialize()
    print("Luntiang Basket running at http://localhost:8000 (OTP values are never printed)")
    ThreadingHTTPServer((os.getenv("LB_HOST", "127.0.0.1"), int(os.getenv("PORT", "8000"))), Handler).serve_forever()
