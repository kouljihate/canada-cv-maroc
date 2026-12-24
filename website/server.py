#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Canada CV Maroc — website server (Python standard library only).

- Serves the public landing page on / and the admin area on /admin.
- Small JSON API: public /api/site (settings + offers) and private /admin/api/*.
- Data is kept in one JSON file (SITE_DATA_PATH, default ./data/site.json).
- Emails: templates + contacts + optional sending through SMTP env vars.

No third-party package is needed. Run: python server.py
"""

import base64
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import smtplib
import sys
import threading
import time
import urllib.parse
from email.message import EmailMessage
from email.utils import formataddr
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DATA_PATH = os.environ.get("SITE_DATA_PATH") or os.path.join(BASE_DIR, "data", "site.json")
DATA_DIR = os.path.dirname(DATA_PATH) or BASE_DIR
VISITS_LOG = os.path.join(DATA_DIR, "visits.log")
STATS_PATH = os.path.join(DATA_DIR, "stats.json")
STATS_LOCK = threading.Lock()
# MongoDB for the request form on the home page (name, email, phone, CV file).
MONGO_URL = os.environ.get("MONGO_URL") or "mongodb://127.0.0.1:27017"
MONGO_DB = os.environ.get("MONGO_DB") or "canada_cv_maroc"
MONGO_COLLECTION = os.environ.get("MONGO_COLLECTION") or "requests"
CV_MAX_BYTES = 4 * 1024 * 1024
CV_EXTENSIONS = (".pdf", ".doc", ".docx")
REQUEST_BODY_LIMIT = 7_000_000
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
_MONGO_CLIENT = None
_MONGO_LOCK = threading.Lock()
PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("HOST", "0.0.0.0")
VERSION = os.environ.get("APP_VERSION", "dev")
COOKIE_NAME = "ccm_admin"
SESSION_TTL = 12 * 3600
PBKDF2_ROUNDS = 240000

LOCK = threading.Lock()

DEFAULT_DATA = {
    "settings": {
        "brandName": "Canada CV Maroc",
        "whatsappDigits": "212711996693",
        "whatsappDisplay": "+212 7 11996693",
        "prefilled": "Canada",
        "heroBadge": "Canadian ATS CV · Delivered in under 24 h",
        "paymentNote": "Payment: CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money. Delivery in under 24 h after payment.",
        "copyright": "© 2026 Canada CV Maroc",
        "siteUrl": "http://127.0.0.1:8080",
    },
    "offers": [
        {
            "id": "basic",
            "name": "Basic",
            "price": "149",
            "currency": "DH",
            "ribbon": "",
            "featured": False,
            "cta": "Choose Basic",
            "features": [
                "1-page Canadian ATS CV in French",
                "Clean layout, ready for job posts",
                "Delivered in under 24 h",
            ],
        },
        {
            "id": "gold",
            "name": "Gold",
            "price": "349",
            "currency": "DH",
            "ribbon": "Best-seller",
            "featured": True,
            "cta": "Choose Gold",
            "features": [
                "Everything in Basic",
                "Cover letter (Lettre de motivation) in French",
                "Your CV sent to 200+ Canadian companies",
            ],
        },
        {
            "id": "vip",
            "name": "VIP",
            "price": "599",
            "currency": "DH",
            "ribbon": "",
            "featured": False,
            "cta": "Choose VIP",
            "features": [
                "Everything in Gold",
                "Personal follow-up",
                "30 days of edits",
                "Interview preparation",
            ],
        },
    ],
    "emails": {
        "templates": [
            {
                "id": "tpl-confirm",
                "name": "Order confirmation",
                "subject": "Canada CV Maroc — We received your request",
                "body": "Hello,\n\nThank you for your request. We received it and we will contact you on WhatsApp.\n\nCanada CV Maroc",
            },
            {
                "id": "tpl-delivery",
                "name": "CV delivered",
                "subject": "Canada CV Maroc — Your CV is ready",
                "body": "Hello,\n\nYour Canadian CV and cover letter are ready. We sent your CV to 200 companies.\n\nCanada CV Maroc",
            },
        ],
        "contacts": [],
        "log": [],
    },
    "security": {},
}

# Keys allowed from the admin UI (anything else is dropped).
SETTINGS_KEYS = (
    "brandName",
    "whatsappDigits",
    "whatsappDisplay",
    "prefilled",
    "heroBadge",
    "paymentNote",
    "copyright",
    "siteUrl",
)


def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def hash_password(password, salt_hex):
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), PBKDF2_ROUNDS)
    return digest.hex()


def clean_text(value, limit=4000):
    if value is None:
        return ""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return text[:limit]


def sanitize_settings(raw, current):
    out = {}
    for key in SETTINGS_KEYS:
        out[key] = clean_text(raw.get(key, current.get(key, "")), 400).strip() or current.get(key, "")
    digits = "".join(ch for ch in out["whatsappDigits"] if ch.isdigit())
    out["whatsappDigits"] = digits
    return out


def sanitize_offers(raw, current):
    if not isinstance(raw, list):
        return current
    out = []
    for index, item in enumerate(raw[:6]):
        if not isinstance(item, dict):
            continue
        base = current[index] if index < len(current) else {}
        features = item.get("features", [])
        if not isinstance(features, list):
            features = []
        features = [clean_text(f, 240).strip() for f in features if clean_text(f, 240).strip()][:12]
        out.append(
            {
                "id": clean_text(base.get("id") or item.get("id") or "offer-%d" % (index + 1), 40),
                "name": clean_text(item.get("name", base.get("name", "")), 80).strip() or "Offer %d" % (index + 1),
                "price": clean_text(item.get("price", base.get("price", "")), 20).strip(),
                "currency": clean_text(item.get("currency", base.get("currency", "DH")), 12).strip() or "DH",
                "ribbon": clean_text(item.get("ribbon", base.get("ribbon", "")), 80).strip(),
                "featured": bool(item.get("featured", base.get("featured", False))),
                "cta": clean_text(item.get("cta", base.get("cta", "")), 80).strip(),
                "features": features,
            }
        )
    return out or current


def sanitize_emails(raw, current):
    out = {"templates": [], "contacts": [], "log": current.get("log", [])}
    templates = raw.get("templates", current.get("templates", [])) if isinstance(raw, dict) else current.get("templates", [])
    contacts = raw.get("contacts", current.get("contacts", [])) if isinstance(raw, dict) else current.get("contacts", [])
    if isinstance(templates, list):
        seen = set()
        for index, item in enumerate(templates[:50]):
            if not isinstance(item, dict):
                continue
            tid = clean_text(item.get("id"), 40) or "tpl-%d" % (index + 1)
            if tid in seen:
                tid = "tpl-%d-%d" % (index + 1, int(time.time()))
            seen.add(tid)
            out["templates"].append(
                {
                    "id": tid,
                    "name": clean_text(item.get("name"), 120).strip() or "Template %d" % (index + 1),
                    "subject": clean_text(item.get("subject"), 240).strip(),
                    "body": clean_text(item.get("body"), 8000),
                }
            )
    if isinstance(contacts, list):
        seen = set()
        for index, item in enumerate(contacts[:2000]):
            if not isinstance(item, dict):
                continue
            email = clean_text(item.get("email"), 200).strip().lower()
            if "@" not in email or email in seen:
                continue
            seen.add(email)
            out["contacts"].append(
                {
                    "id": clean_text(item.get("id"), 40) or "c-%d" % (index + 1),
                    "email": email,
                    "name": clean_text(item.get("name"), 120).strip(),
                    "note": clean_text(item.get("note"), 240).strip(),
                    "added": clean_text(item.get("added"), 30) or now_iso(),
                }
            )
    return out


def mongo_collection():
    """Return the requests collection (pymongo is imported only when needed)."""
    global _MONGO_CLIENT
    from pymongo import MongoClient

    with _MONGO_LOCK:
        if _MONGO_CLIENT is None:
            _MONGO_CLIENT = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)
        return _MONGO_CLIENT[MONGO_DB][MONGO_COLLECTION]


def reset_mongo_client():
    global _MONGO_CLIENT
    with _MONGO_LOCK:
        if _MONGO_CLIENT is not None:
            try:
                _MONGO_CLIENT.close()
            except Exception:  # noqa: BLE001 - ignore close errors
                pass
            _MONGO_CLIENT = None


def parse_ats(body):
    """Check the optional ATS fields. Returns (ats dict or None, error message)."""
    raw = body.get("ats")
    if raw is None:
        return None, None
    if not isinstance(raw, dict):
        return None, "Invalid ATS fields."
    ats = {
        "jobTitle": clean_text(raw.get("jobTitle"), 160).strip(),
        "education": clean_text(raw.get("education"), 600).strip(),
        "experience": clean_text(raw.get("experience"), 1000).strip(),
        "skills": clean_text(raw.get("skills"), 1000).strip(),
        "languages": clean_text(raw.get("languages"), 300).strip(),
    }
    if not ats["jobTitle"] or not ats["education"] or not ats["experience"] or not ats["skills"]:
        return None, "Fill the ATS fields: job, education, experience and skills."
    return ats, None


def parse_request(body):
    """Check the request form fields. Returns (document, error message).
    At least one option is required: a CV file or the ATS fields (or both).
    """
    if not isinstance(body, dict):
        return None, "Invalid request."
    name = clean_text(body.get("name"), 120).strip()
    email = clean_text(body.get("email"), 200).strip().lower()
    phone = clean_text(body.get("phone"), 40).strip()
    if len(name) < 2:
        return None, "Write your full name."
    if not EMAIL_RE.match(email):
        return None, "Write a valid email address."
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 6 or len(digits) > 20 or any(ch not in "+0123456789 -()" for ch in phone):
        return None, "Write a valid phone number."

    doc = {"createdAt": now_iso(), "name": name, "email": email, "phone": phone}

    # Option 1: a regular CV file.
    filename = clean_text(body.get("cvName"), 200).strip().replace("\\", "/").split("/")[-1][:200]
    raw_b64 = body.get("cvData")
    has_cv = bool(filename) or (isinstance(raw_b64, str) and bool(raw_b64))
    if has_cv:
        if not filename.lower().endswith(CV_EXTENSIONS):
            return None, "Upload your CV as PDF, DOC or DOCX."
        if not isinstance(raw_b64, str) or not raw_b64:
            return None, "Upload your CV file."
        if raw_b64.startswith("data:") and "," in raw_b64:
            raw_b64 = raw_b64.split(",", 1)[1]
        try:
            cv_bytes = base64.b64decode(raw_b64, validate=True)
        except ValueError:
            return None, "The CV file could not be read."
        if not cv_bytes:
            return None, "The CV file is empty."
        if len(cv_bytes) > CV_MAX_BYTES:
            return None, "The CV file is too big (4 MB maximum)."
        contentType = clean_text(body.get("cvType"), 100).strip() or mimetypes.guess_type(filename)[0] or "application/octet-stream"
        doc["cv"] = {
            "filename": filename,
            "contentType": contentType,
            "size": len(cv_bytes),
            "sha256": hashlib.sha256(cv_bytes).hexdigest(),
            "data": cv_bytes,
        }

    # Option 2: the ATS fields.
    ats, error = parse_ats(body)
    if error:
        return None, error
    if ats:
        doc["ats"] = ats

    if not has_cv and not ats:
        return None, "Choose one or both: a CV file or the ATS fields."

    return doc, None


def load_data():
    with LOCK:
        data = None
        if os.path.exists(DATA_PATH):
            try:
                with open(DATA_PATH, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
            except (OSError, ValueError):
                data = None
        if not isinstance(data, dict):
            data = json.loads(json.dumps(DEFAULT_DATA))
        changed = False
        for key in ("settings", "offers", "emails", "security"):
            if key not in data:
                data[key] = json.loads(json.dumps(DEFAULT_DATA.get(key, {})))
                changed = True
        for key, value in DEFAULT_DATA["settings"].items():
            if key not in data["settings"]:
                data["settings"][key] = value
                changed = True

        sec = data["security"]
        if not sec.get("secret"):
            sec["secret"] = secrets.token_hex(32)
            changed = True
        env_user = os.environ.get("ADMIN_USERNAME", "admin").strip() or "admin"
        env_password = os.environ.get("ADMIN_PASSWORD", "admin123")
        # Repair stale credentials so admin/admin123 works even with old data.
        stored_salt = sec.get("salt")
        stored_user = sec.get("username")
        stored_hash = sec.get("passwordHash")
        needs_reset = (
            not stored_salt
            or not stored_hash
            or not stored_user
            or stored_user != env_user
            or (isinstance(stored_salt, str) and stored_hash != hash_password(env_password, stored_salt))
        )
        if needs_reset:
            sec["salt"] = secrets.token_hex(16)
            sec["username"] = env_user
            sec["passwordHash"] = hash_password(env_password, sec["salt"])
            changed = True
        if changed:
            save_data(data)
        return data


def save_data(data):
    folder = os.path.dirname(DATA_PATH)
    if folder:
        os.makedirs(folder, exist_ok=True)
    tmp = DATA_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_PATH)


def _read_stats():
    try:
        with open(STATS_PATH, "r", encoding="utf-8") as fh:
            stats = json.load(fh)
    except (OSError, ValueError):
        stats = {}
    if not isinstance(stats, dict):
        stats = {}
    stats.setdefault("totalViews", 0)
    stats.setdefault("todayDate", "")
    stats.setdefault("todayViews", 0)
    stats.setdefault("seen", [])
    return stats


def _write_stats(stats):
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = STATS_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False)
    os.replace(tmp, STATS_PATH)


def record_visit(data, ip, kind, path, query, referrer, user_agent, language, visitor=""):
    """Append one line to visits.log (datetime UTC, IP, page, referrer, browser).
    Home page views also update the counters in stats.json."""
    today = time.strftime("%Y-%m-%d", time.gmtime())
    entry = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "kind": kind,
        "ip": ip,
        "visitor": (visitor or "")[:32],
        "path": path,
        "query": query[:200],
        "referrer": referrer[:300],
        "userAgent": user_agent[:300],
        "language": language[:80],
    }
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(VISITS_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass
    if kind != "page":
        return
    # Unique visitors use the browser cookie id when it exists, else the IP.
    digest = hashlib.sha256((data["security"]["secret"] + "|" + (visitor or ip)).encode("utf-8")).hexdigest()[:20]
    with STATS_LOCK:
        stats = _read_stats()
        stats["totalViews"] += 1
        if stats["todayDate"] != today:
            stats["todayDate"] = today
            stats["todayViews"] = 0
        stats["todayViews"] += 1
        if digest not in stats["seen"]:
            stats["seen"].append(digest)
        _write_stats(stats)


def stats_summary():
    with STATS_LOCK:
        stats = _read_stats()
    today = time.strftime("%Y-%m-%d", time.gmtime())
    today_views = stats["todayViews"] if stats["todayDate"] == today else 0
    return {
        "totalViews": stats["totalViews"],
        "uniqueVisitors": len(stats["seen"]),
        "todayViews": today_views,
    }


def recent_visits(limit=25):
    entries = []
    try:
        with open(VISITS_LOG, "r", encoding="utf-8") as fh:
            lines = fh.readlines()[-limit:]
    except OSError:
        return entries
    for line in lines:
        try:
            entries.append(json.loads(line))
        except ValueError:
            pass
    entries.reverse()
    return entries


def _last_days(count=14):
    """UTC dates for the last `count` days, oldest first."""
    now = time.time()
    days = []
    for offset in range(count - 1, -1, -1):
        days.append(time.strftime("%Y-%m-%d", time.gmtime(now - offset * 86400)))
    return days


def _lang_key(header):
    """First language tag from an Accept-Language header, e.g. fr, ar, en."""
    first = (header or "").split(",")[0].split(";")[0].strip().lower()
    if not first:
        return "unknown"
    return (first.split("-")[0] or "unknown")[:12]


def activity_stats(data):
    """Graphic statistics for the admin Admin tab: visits, requests, emails."""
    days = _last_days(14)
    per_day = {d: {"date": d, "visits": 0, "requests": 0, "emails": 0} for d in days}
    languages = {}
    referrers = {}
    admin_visits = 0
    page_views_logged = 0
    try:
        with open(VISITS_LOG, "r", encoding="utf-8") as fh:
            for line in fh:
                try:
                    entry = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(entry, dict):
                    continue
                kind = entry.get("kind")
                day = str(entry.get("at") or "")[:10]
                if kind == "page":
                    page_views_logged += 1
                    if day in per_day:
                        per_day[day]["visits"] += 1
                    lang = _lang_key(entry.get("language"))
                    languages[lang] = languages.get(lang, 0) + 1
                    ref = str(entry.get("referrer") or "").strip()
                    if ref:
                        source = urllib.parse.urlparse(ref).netloc.lower() or ref[:60]
                    else:
                        source = "direct"
                    source = source[:60]
                    referrers[source] = referrers.get(source, 0) + 1
                elif kind == "admin":
                    admin_visits += 1
    except OSError:
        pass

    requests_total = 0
    database_ok = True
    try:
        collection = mongo_collection()
        requests_total = collection.count_documents({})
        for doc in collection.find({}, {"createdAt": 1, "_id": 0}):
            day = str(doc.get("createdAt") or "")[:10]
            if day in per_day:
                per_day[day]["requests"] += 1
    except Exception:  # noqa: BLE001 - keep the stats page usable when MongoDB is down
        database_ok = False
        reset_mongo_client()

    emails_sent = 0
    emails_failed = 0
    for item in data["emails"].get("log", []):
        if not isinstance(item, dict):
            continue
        if item.get("status") == "sent":
            emails_sent += 1
            day = str(item.get("at") or "")[:10]
            if day in per_day:
                per_day[day]["emails"] += 1
        else:
            emails_failed += 1

    def top(counts, limit):
        return [{"name": k, "count": v} for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]

    return {
        "days": [per_day[d] for d in days],
        "summary": stats_summary(),
        "totals": {
            "requests": requests_total,
            "adminVisits": admin_visits,
            "pageViewsLogged": page_views_logged,
            "emailsSent": emails_sent,
            "emailsFailed": emails_failed,
            "contacts": len(data["emails"].get("contacts", [])),
            "templates": len(data["emails"].get("templates", [])),
            "offers": len(data.get("offers", [])),
        },
        "languages": top(languages, 8),
        "referrers": top(referrers, 6),
        "database": database_ok,
    }


def public_site(data):
    return {
        "version": VERSION,
        "settings": data["settings"],
        "offers": data["offers"],
        "visits": stats_summary(),
    }


def make_token(data, username):
    payload = json.dumps({"u": username, "exp": time.time() + SESSION_TTL}).encode("utf-8")
    body = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
    sig = hmac.new(data["security"]["secret"].encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    return body + "." + sig


def read_token(data, token):
    if not token or "." not in token:
        return None
    body, sig = token.rsplit(".", 1)
    expected = hmac.new(data["security"]["secret"].encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)).decode("utf-8"))
    except (ValueError, TypeError):
        return None
    if payload.get("exp", 0) < time.time():
        return None
    return payload.get("u")


def smtp_config():
    host = os.environ.get("SMTP_HOST", "").strip()
    if not host:
        return None
    return {
        "host": host,
        "port": int(os.environ.get("SMTP_PORT", "587") or "587"),
        "user": os.environ.get("SMTP_USER", "").strip(),
        "password": os.environ.get("SMTP_PASS", ""),
        "sender": os.environ.get("SMTP_FROM", "").strip() or os.environ.get("SMTP_USER", "").strip(),
        "tls": os.environ.get("SMTP_TLS", "1") not in ("0", "false", "no"),
        "senderName": os.environ.get("SMTP_FROM_NAME", "Canada CV Maroc").strip() or "Canada CV Maroc",
    }


def send_email(config, to_email, subject, body):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = formataddr((config["senderName"], config["sender"]))
    message["To"] = to_email
    message.set_content(body)
    if config["port"] == 465:
        server = smtplib.SMTP_SSL(config["host"], config["port"], timeout=20)
    else:
        server = smtplib.SMTP(config["host"], config["port"], timeout=20)
        if config["tls"]:
            server.starttls()
    try:
        if config["user"]:
            server.login(config["user"], config["password"])
        server.send_message(message)
    finally:
        try:
            server.quit()
        except smtplib.SMTPException:
            pass


class Handler(BaseHTTPRequestHandler):
    server_version = "CCMWebsite"
    protocol_version = "HTTP/1.1"

    # ---------- helpers ----------

    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (now_iso(), fmt % args))
        sys.stdout.flush()

    def send_json(self, payload, status=200, extra_headers=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (extra_headers or []):
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path, cache=False, headers=None):
        if not os.path.isfile(path):
            self.send_json({"error": "Not found"}, 404)
            return
        ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
        if path.endswith(".woff2"):
            ctype = "font/woff2"
        elif path.endswith(".ttf"):
            ctype = "font/ttf"
        elif path.endswith(".otf"):
            ctype = "font/otf"
        elif path.endswith(".svg"):
            ctype = "image/svg+xml"
        elif path.endswith(".js"):
            ctype = "text/javascript; charset=utf-8"
        elif path.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        elif path.endswith(".html"):
            ctype = "text/html; charset=utf-8"
        with open(path, "rb") as fh:
            body = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "public, max-age=2592000" if cache else "no-cache")
        for key, value in (headers or []):
            self.send_header(key, value)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()
        self.wfile.write(body)

    def read_body(self, limit=2_000_000):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None
        if length <= 0 or length > limit:
            return None
        raw = self.rfile.read(length)
        try:
            return json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None

    def client_ip(self):
        forwarded = self.headers.get("X-Forwarded-For", "")
        if forwarded:
            return forwarded.split(",")[0].strip()[:64]
        return (self.client_address[0] if self.client_address else "")[:64]

    def visitor_cookie(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except Exception:
            return ""
        if "ccm_vid" not in cookie:
            return ""
        value = cookie["ccm_vid"].value
        if 8 <= len(value) <= 32 and all(ch in "0123456789abcdef" for ch in value):
            return value
        return ""

    def cookie_user(self, data):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
        except Exception:
            return None
        if COOKIE_NAME not in cookie:
            return None
        return read_token(data, cookie[COOKIE_NAME].value)

    def require_admin(self, data):
        user = self.cookie_user(data)
        if not user:
            self.send_json({"error": "Not logged in."}, 401)
            return None
        return user

    # ---------- GET ----------

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        data = load_data()

        if path == "/health":
            return self.send_json({"ok": True, "version": VERSION})
        if path == "/api/site":
            return self.send_json(public_site(data))
        if path == "/":
            parsed = urllib.parse.urlparse(self.path)
            visitor = self.visitor_cookie()
            extra = []
            if not visitor:
                visitor = secrets.token_hex(8)
                extra.append(("Set-Cookie", "ccm_vid=%s; Path=/; Max-Age=31536000; SameSite=Lax" % visitor))
            record_visit(
                data,
                self.client_ip(),
                "page",
                "/",
                parsed.query,
                self.headers.get("Referer", ""),
                self.headers.get("User-Agent", ""),
                self.headers.get("Accept-Language", ""),
                visitor=visitor,
            )
            return self.send_file(os.path.join(BASE_DIR, "index.html"), headers=extra)
        if path in ("/admin", "/admin.html"):
            parsed = urllib.parse.urlparse(self.path)
            record_visit(
                data,
                self.client_ip(),
                "admin",
                path,
                parsed.query,
                self.headers.get("Referer", ""),
                self.headers.get("User-Agent", ""),
                self.headers.get("Accept-Language", ""),
            )
            return self.send_file(os.path.join(BASE_DIR, "admin.html"))
        if path.startswith("/static/"):
            rel = urllib.parse.unquote(path[len("/static/"):])
            target = os.path.normpath(os.path.join(STATIC_DIR, rel))
            if not target.startswith(STATIC_DIR + os.sep):
                return self.send_json({"error": "Forbidden"}, 403)
            return self.send_file(target, cache=True)
        if path == "/admin/api/session":
            user = self.cookie_user(data)
            return self.send_json({"loggedIn": bool(user), "username": user or "", "version": VERSION})
        if path == "/admin/api/visits":
            user = self.require_admin(data)
            if not user:
                return
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            try:
                limit = int(query.get("limit", ["100"])[0])
            except (ValueError, TypeError):
                limit = 100
            limit = max(1, min(limit, 1000))
            entries = recent_visits(limit)
            total_lines = 0
            try:
                with open(VISITS_LOG, "r", encoding="utf-8") as fh:
                    total_lines = sum(1 for _ in fh)
            except OSError:
                pass
            return self.send_json(
                {
                    "summary": stats_summary(),
                    "entries": entries,
                    "shown": len(entries),
                    "totalLogged": total_lines,
                    "logFile": "data/visits.log",
                }
            )
        if path == "/admin/api/stats":
            user = self.require_admin(data)
            if not user:
                return
            return self.send_json(activity_stats(data))
        if path == "/admin/api/data":
            user = self.require_admin(data)
            if not user:
                return
            return self.send_json(
                {
                    "version": VERSION,
                    "username": user,
                    "settings": data["settings"],
                    "offers": data["offers"],
                    "emails": data["emails"],
                    "smtpConfigured": smtp_config() is not None,
                    "visits": {"summary": stats_summary(), "recent": recent_visits(25), "logFile": "data/visits.log"},
                }
            )
        return self.send_json({"error": "Not found"}, 404)

    # ---------- POST ----------

    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        data = load_data()

        if path == "/api/requests":
            # Public request form on the home page. Saved in MongoDB.
            body = self.read_body(limit=REQUEST_BODY_LIMIT)
            if body is None:
                return self.send_json({"error": "The form data is missing, not valid or too big."}, 400)
            doc, error = parse_request(body)
            if error:
                return self.send_json({"error": error}, 400)
            doc["language"] = clean_text(body.get("language"), 20).strip()
            doc["ip"] = self.client_ip()
            doc["userAgent"] = clean_text(self.headers.get("User-Agent", ""), 300)
            try:
                result = mongo_collection().insert_one(doc)
            except Exception as exc:  # noqa: BLE001 - report any database error
                reset_mongo_client()
                sys.stdout.write("[%s] request save failed: %s\n" % (now_iso(), exc))
                sys.stdout.flush()
                return self.send_json({"error": "The database is not available. Try again later."}, 503)
            return self.send_json({"ok": True, "id": str(result.inserted_id)}, 201)

        if path == "/admin/api/login":
            body = self.read_body() or {}
            username = clean_text(body.get("username"), 80).strip()
            password = clean_text(body.get("password"), 200)
            sec = data["security"]
            time.sleep(0.4)
            if username != sec.get("username") or not hmac.compare_digest(
                hash_password(password, sec["salt"]), sec["passwordHash"]
            ):
                return self.send_json({"error": "Wrong username or password."}, 401)
            token = make_token(data, username)
            cookie = "%s=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=%d" % (COOKIE_NAME, token, SESSION_TTL)
            return self.send_json({"ok": True, "username": username}, 200, [("Set-Cookie", cookie)])

        if path == "/admin/api/logout":
            cookie = "%s=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0" % COOKIE_NAME
            return self.send_json({"ok": True}, 200, [("Set-Cookie", cookie)])

        if path == "/admin/api/password":
            user = self.require_admin(data)
            if not user:
                return
            body = self.read_body() or {}
            current = clean_text(body.get("current"), 200)
            new = clean_text(body.get("new"), 200)
            sec = data["security"]
            if not hmac.compare_digest(hash_password(current, sec["salt"]), sec["passwordHash"]):
                return self.send_json({"error": "Current password is wrong."}, 400)
            if len(new) < 6:
                return self.send_json({"error": "New password must have at least 6 characters."}, 400)
            with LOCK:
                sec["salt"] = secrets.token_hex(16)
                sec["passwordHash"] = hash_password(new, sec["salt"])
                sec["updatedAt"] = now_iso()
                save_data(data)
            cookie = "%s=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0" % COOKIE_NAME
            return self.send_json({"ok": True, "message": "Password changed. Log in again."}, 200, [("Set-Cookie", cookie)])

        if path == "/admin/api/emails/send":
            user = self.require_admin(data)
            if not user:
                return
            config = smtp_config()
            if config is None:
                return self.send_json(
                    {"error": "SMTP is not configured. Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS and SMTP_FROM on the website container."},
                    400,
                )
            body = self.read_body() or {}
            template = None
            for item in data["emails"]["templates"]:
                if item["id"] == body.get("templateId"):
                    template = item
                    break
            if not template:
                return self.send_json({"error": "Choose a template first."}, 400)
            recipients = body.get("to", [])
            if not isinstance(recipients, list):
                recipients = []
            recipients = [clean_text(r, 200).strip().lower() for r in recipients]
            recipients = [r for r in recipients if "@" in r][:200]
            if not recipients:
                return self.send_json({"error": "Add at least one email address."}, 400)
            sent, failed = [], []
            for address in recipients:
                try:
                    send_email(config, address, template["subject"], template["body"])
                    sent.append(address)
                except Exception as exc:  # noqa: BLE001 - keep the log readable
                    failed.append({"email": address, "error": str(exc)[:160]})
            with LOCK:
                log = data["emails"].setdefault("log", [])
                for address in sent:
                    log.insert(0, {"at": now_iso(), "email": address, "template": template["name"], "status": "sent"})
                for item in failed:
                    log.insert(0, {"at": now_iso(), "email": item["email"], "template": template["name"], "status": "failed"})
                del log[80:]
                save_data(data)
            return self.send_json({"sent": sent, "failed": failed})

        return self.send_json({"error": "Not found"}, 404)

    # ---------- PUT ----------

    def do_PUT(self):
        path = urllib.parse.urlparse(self.path).path.rstrip("/") or "/"
        data = load_data()
        user = self.require_admin(data)
        if not user:
            return
        body = self.read_body() or {}

        if path == "/admin/api/settings":
            raw = body.get("settings") if isinstance(body.get("settings"), dict) else body
            with LOCK:
                data["settings"] = sanitize_settings(raw, data["settings"])
                save_data(data)
            return self.send_json({"ok": True, "settings": data["settings"]})

        if path == "/admin/api/offers":
            raw = body.get("offers") if isinstance(body.get("offers"), list) else body
            with LOCK:
                data["offers"] = sanitize_offers(raw, data["offers"])
                save_data(data)
            return self.send_json({"ok": True, "offers": data["offers"]})

        if path == "/admin/api/emails":
            with LOCK:
                data["emails"] = sanitize_emails(body, data["emails"])
                save_data(data)
            return self.send_json({"ok": True, "emails": data["emails"]})

        return self.send_json({"error": "Not found"}, 404)


def main():
    load_data()
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    sys.stdout.write("Canada CV Maroc website %s on http://%s:%d (admin at /admin, data: %s)\n" % (VERSION, HOST, PORT, DATA_PATH))
    sys.stdout.flush()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
