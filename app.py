# -*- coding: utf-8 -*-
"""Canada CV Maroc — Streamlit web app.

Runs on Streamlit Cloud and locally:  streamlit run app.py
Data is stored in MongoDB (Atlas) when MONGO_URL is set, else in a local
fallback file.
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
import time
from datetime import datetime, timedelta
from email.message import EmailMessage
from email.utils import formataddr

import pandas as pd
import streamlit as st
from pymongo import MongoClient

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
APP_VERSION = os.environ.get("APP_VERSION", "2.1.2")

DEFAULT_DATA = {
    "settings": {
        "brandName": "Canada CV Maroc",
        "whatsappDigits": "212711996693",
        "whatsappDisplay": "+212 7 11996693",
        "prefilled": "Canada",
        "heroBadge": "Canadian ATS CV · Delivered in under 24 h",
        "paymentNote": "Payment: CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money. Delivery in under 24 h after payment.",
        "copyright": "© 2026 Canada CV Maroc",
        "siteUrl": "",
    },
    "offers": [
        {"id": "basic", "name": "Basic", "price": "149", "currency": "DH", "ribbon": "", "featured": False, "cta": "Choose Basic",
         "features": ["1-page Canadian ATS CV in French", "Clean layout, ready for job posts", "Delivered in under 24 h"]},
        {"id": "gold", "name": "Gold", "price": "349", "currency": "DH", "ribbon": "Best-seller", "featured": True, "cta": "Choose Gold",
         "features": ["Everything in Basic", "Cover letter (Lettre de motivation) in French", "Your CV sent to 200+ Canadian companies"]},
        {"id": "vip", "name": "VIP", "price": "599", "currency": "DH", "ribbon": "", "featured": False, "cta": "Choose VIP",
         "features": ["Everything in Gold", "Personal follow-up", "30 days of edits", "Interview preparation"]},
    ],
    "emails": {"templates": [
        {"id": "tpl-confirm", "name": "Order confirmation", "subject": "Canada CV Maroc — We received your request",
         "body": "Hello,\n\nThank you for your request. We received it and we will contact you on WhatsApp.\n\nCanada CV Maroc"},
        {"id": "tpl-delivery", "name": "CV delivered", "subject": "Canada CV Maroc — Your CV is ready",
         "body": "Hello,\n\nYour Canadian CV and cover letter are ready. We sent your CV to 200 companies.\n\nCanada CV Maroc"},
    ], "contacts": [], "log": []},
    "security": {},
}

SETTINGS_KEYS = ("brandName", "whatsappDigits", "whatsappDisplay", "prefilled", "heroBadge", "paymentNote", "copyright", "siteUrl")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
CV_EXTENSIONS = (".pdf", ".doc", ".docx")
CV_MAX_BYTES = 4 * 1024 * 1024


def get_secret(key, default=""):
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    return os.environ.get(key, default)


MONGO_URL = get_secret("MONGO_URL", "mongodb://127.0.0.1:27017")
MONGO_DB = get_secret("MONGO_DB", "canada_cv_maroc")
MONGO_COLLECTION = get_secret("MONGO_COLLECTION", "requests")
ADMIN_USERNAME = get_secret("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD", "admin123")

# --------------------------------------------------------------------------- #
# Fonts (base64, no CDN)
# --------------------------------------------------------------------------- #
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "website", "static", "fonts")


def _b64_font(path):
    try:
        with open(path, "rb") as fh:
            return base64.b64encode(fh.read()).decode("ascii")
    except OSError:
        return None


def inject_fonts():
    css = []
    mapping = [
        ("Comfortaa", "400", "normal", "comfortaa-latin-400-normal.woff2", "woff2"),
        ("Comfortaa", "600", "normal", "comfortaa-latin-600-normal.woff2", "woff2"),
        ("Comfortaa", "700", "normal", "comfortaa-latin-700-normal.woff2", "woff2"),
        ("VIP Rawy", "400", "normal", "VIPRawy-Regular.ttf", "truetype"),
        ("VIP Rawy", "700", "normal", "VIPRawy-Bold.otf", "opentype"),
    ]
    for family, weight, style, fname, fmt in mapping:
        data = _b64_font(os.path.join(FONT_DIR, fname))
        if data:
            css.append(
                "@font-face{font-family:'%s';font-weight:%s;font-style:%s;"
                "src:url('data:font/%s;base64,%s') format('%s');font-display:swap;}"
                % (family, weight, style, fmt, data, fmt)
            )
    if css:
        st.markdown("<style>" + "".join(css) + """
        html,body,[class*="css"]{font-family:'Comfortaa',sans-serif;}
        .ar-text,.ar{font-family:'VIP Rawy',sans-serif;}
        .num{font-family:'Comfortaa',sans-serif;}
        </style>""", unsafe_allow_html=True)


# --------------------------------------------------------------------------- #
# MongoDB helpers
# --------------------------------------------------------------------------- #
_mongo_client = None


def mongo_client():
    global _mongo_client
    if _mongo_client is None:
        try:
            _mongo_client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=3000)
            _mongo_client.admin.command("ping")
        except Exception:
            _mongo_client = None
    return _mongo_client


def mongo_collection(name):
    c = mongo_client()
    if c is None:
        return None
    return c[MONGO_DB][name]


def mongo_ok():
    return mongo_client() is not None


# --------------------------------------------------------------------------- #
# Site data (settings, offers, emails, security) — stored in Mongo "site" doc
# --------------------------------------------------------------------------- #
SITE_DOC_ID = "site"


def load_site():
    col = mongo_collection("site")
    if col is not None:
        doc = col.find_one({"_id": SITE_DOC_ID})
        if doc:
            doc.pop("_id", None)
            # ensure keys
            for k in ("settings", "offers", "emails", "security"):
                if k not in doc:
                    doc[k] = json.loads(json.dumps(DEFAULT_DATA[k]))
            return doc
        # seed
        seed = json.loads(json.dumps(DEFAULT_DATA))
        try:
            col.insert_one({"_id": SITE_DOC_ID, **seed})
        except Exception:
            pass
        return seed
    # fallback: local file
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "site.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            for k in ("settings", "offers", "emails", "security"):
                if k not in data:
                    data[k] = json.loads(json.dumps(DEFAULT_DATA[k]))
            return data
    except (OSError, ValueError):
        pass
    return json.loads(json.dumps(DEFAULT_DATA))


def save_site(data):
    col = mongo_collection("site")
    if col is not None:
        payload = json.loads(json.dumps(data))
        payload["_id"] = SITE_DOC_ID
        try:
            col.replace_one({"_id": SITE_DOC_ID}, payload, upsert=True)
            return True
        except Exception:
            return False
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "site.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        return True
    except OSError:
        return False


def now_iso():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def clean_text(value, limit=4000):
    if value is None:
        return ""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return text[:limit]


def hash_password(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 240000).hex()


def ensure_security(data):
    sec = data.get("security", {})
    if not isinstance(sec, dict):
        sec = {}
    # Seed or repair the admin credentials so admin/admin123 works even when
    # a stale site document (MongoDB or local file) stores an old password.
    stored_user = sec.get("username")
    stored_hash = sec.get("passwordHash")
    stored_salt = sec.get("salt")
    needs_reset = (
        not stored_salt
        or not stored_hash
        or not stored_user
        or stored_user != ADMIN_USERNAME
        or (isinstance(stored_salt, str) and stored_hash != hash_password(ADMIN_PASSWORD, stored_salt))
    )
    if needs_reset:
        salt = secrets.token_hex(16)
        sec = {"username": ADMIN_USERNAME, "salt": salt, "passwordHash": hash_password(ADMIN_PASSWORD, salt)}
        data["security"] = sec
        save_site(data)
    return sec


# --------------------------------------------------------------------------- #
# i18n
# --------------------------------------------------------------------------- #
LANGS = {
    "ar": "العربية",
    "fr": "Français",
    "en": "English",
    "ar-en": "العربية / English",
    "ar-fr": "العربية / Français",
}

T = {
    "hero_title": {
        "ar": "سيرة ذاتية كندية (ATS) — تسليم في أقل من 24 ساعة",
        "fr": "CV canadien (ATS) — livré en moins de 24 h",
        "en": "Canadian ATS CV — delivered in under 24 h",
        "ar-en": "سيرة ذاتية كندية (ATS) — Canadian ATS CV",
        "ar-fr": "سيرة ذاتية كندية (ATS) — CV canadien (ATS)",
    },
    "request_title": {
        "ar": "طلب خدمة",
        "fr": "Demander un service",
        "en": "Request a service",
        "ar-en": "طلب خدمة / Request a service",
        "ar-fr": "طلب خدمة / Demander un service",
    },
    "name": {"ar": "الاسم الكامل", "fr": "Nom complet", "en": "Full name",
              "ar-en": "الاسم الكامل / Full name", "ar-fr": "الاسم الكامل / Nom complet"},
    "email": {"ar": "البريد الإلكتروني", "fr": "E-mail", "en": "Email",
               "ar-en": "البريد الإلكتروني / Email", "ar-fr": "البريد الإلكتروني / E-mail"},
    "phone": {"ar": "الهاتف", "fr": "Téléphone", "en": "Phone",
              "ar-en": "الهاتف / Phone", "ar-fr": "الهاتف / Téléphone"},
    "cv": {"ar": "السيرة الذاتية (PDF/DOC/DOCX)", "fr": "CV (PDF/DOC/DOCX)", "en": "CV (PDF/DOC/DOCX)",
            "ar-en": "السيرة الذاتية (CV) PDF/DOC/DOCX", "ar-fr": "السيرة الذاتية (CV) PDF/DOC/DOCX"},
    "way_cv": {"ar": "لدي سيرة ذاتية عادية", "fr": "J'ai un CV normal", "en": "I have a regular CV",
               "ar-en": "لدي سيرة ذاتية عادية / Regular CV", "ar-fr": "لدي سيرة ذاتية عادية / CV normal"},
    "way_ats": {"ar": "أملأ حقول ATS", "fr": "Je remplis les champs ATS", "en": "I fill the ATS fields",
                "ar-en": "أملأ حقول ATS / Fill ATS fields", "ar-fr": "أملأ حقول ATS / Remplir les champs ATS"},
    "way_hint": {"ar": "اختر خياراً واحداً أو كليهما. خيار واحد على الأقل مطلوب.", "fr": "Choisissez une option ou les deux. Au moins une est obligatoire.",
                 "en": "Choose one option or both. At least one is required.",
                 "ar-en": "اختر خياراً واحداً أو كليهما / Choose one or both", "ar-fr": "اختر خياراً واحداً أو كليهما / Choisissez une ou les deux"},
    "need_way": {"ar": "اختر خياراً واحداً على الأقل: أضف سيرتك الذاتية أو املأ حقول ATS.", "fr": "Choisissez au moins une option : ajoutez votre CV ou remplissez les champs ATS.",
                 "en": "Choose at least one option: a CV file or the ATS fields.",
                 "ar-en": "اختر خياراً واحداً على الأقل / Choose at least one option", "ar-fr": "اختر خياراً واحداً على الأقل / Choisissez au moins une option"},
    "need_ats": {"ar": "املأ حقول ATS: الوظيفة، التكوين، الخبرة والمهارات.", "fr": "Remplissez les champs ATS : poste, formation, expérience et compétences.",
                 "en": "Fill the ATS fields: job, education, experience and skills.",
                 "ar-en": "املأ حقول ATS / Fill the ATS fields", "ar-fr": "املأ حقول ATS / Remplissez les champs ATS"},
    "ats_job": {"ar": "الوظيفة المستهدفة", "fr": "Poste visé", "en": "Target job",
                "ar-en": "الوظيفة المستهدفة / Target job", "ar-fr": "الوظيفة المستهدفة / Poste visé"},
    "ats_education": {"ar": "التكوين / الشهادة", "fr": "Formation / diplôme", "en": "Education / diploma",
                      "ar-en": "التكوين / Education", "ar-fr": "التكوين / Formation"},
    "ats_experience": {"ar": "الخبرة (السنوات والمناصب)", "fr": "Expérience (années et postes)", "en": "Experience (years and jobs)",
                       "ar-en": "الخبرة / Experience", "ar-fr": "الخبرة / Expérience"},
    "ats_skills": {"ar": "المهارات / الكلمات المفتاحية", "fr": "Compétences / mots-clés", "en": "Skills / keywords",
                   "ar-en": "المهارات / Skills", "ar-fr": "المهارات / Compétences"},
    "ats_languages": {"ar": "اللغات", "fr": "Langues", "en": "Languages",
                      "ar-en": "اللغات / Languages", "ar-fr": "اللغات / Langues"},
    "submit": {"ar": "إرسال الطلب", "fr": "Envoyer la demande", "en": "Send request",
               "ar-en": "إرسال / Send", "ar-fr": "إرسال / Envoyer"},
    "admin": {"ar": "الإدارة", "fr": "Administration", "en": "Admin",
              "ar-en": "الإدارة / Admin", "ar-fr": "الإدارة / Administration"},
    "login": {"ar": "تسجيل الدخول", "fr": "Connexion", "en": "Login",
              "ar-en": "تسجيل الدخول / Login", "ar-fr": "تسجيل الدخول / Connexion"},
    "logout": {"ar": "تسجيل الخروج", "fr": "Déconnexion", "en": "Log out",
               "ar-en": "تسجيل الخروج / Log out", "ar-fr": "تسجيل الخروج / Déconnexion"},
    "home": {"ar": "الرئيسية", "fr": "Accueil", "en": "Home",
             "ar-en": "الرئيسية / Home", "ar-fr": "الرئيسية / Accueil"},
}


def t(key, lang):
    return T.get(key, {}).get(lang, key)


def is_rtl(lang):
    return lang.startswith("ar")


# --------------------------------------------------------------------------- #
# Session state
# --------------------------------------------------------------------------- #
if "site" not in st.session_state:
    st.session_state.site = load_site()
if "lang" not in st.session_state:
    st.session_state.lang = "ar-fr"
if "admin_auth" not in st.session_state:
    st.session_state.admin_auth = False
if "visited" not in st.session_state:
    st.session_state.visited = False

site = st.session_state.site
ensure_security(site)

# visit tracking
if not st.session_state.visited:
    st.session_state.visited = True
    col = mongo_collection("visits")
    if col is not None:
        try:
            col.insert_one({"createdAt": now_iso(), "ip": st.context.ip_address, "ua": ""})
        except Exception:
            pass


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def whatsapp_link(settings):
    digits = settings.get("whatsappDigits", "")
    msg = settings.get("prefilled", "Canada")
    return "https://wa.me/%s?text=%s" % (digits, msg.replace(" ", "%20"))


def visit_count():
    col = mongo_collection("visits")
    if col is not None:
        try:
            return col.count_documents({})
        except Exception:
            return 0
    return 0


def requests_list():
    col = mongo_collection(MONGO_COLLECTION)
    if col is None:
        return []
    try:
        return list(col.find().sort("createdAt", -1).limit(200))
    except Exception:
        return []


def send_email_smtp(to, subject, body):
    host = get_secret("SMTP_HOST", "")
    if not host:
        return False, "SMTP not configured."
    port = int(get_secret("SMTP_PORT", "587"))
    user = get_secret("SMTP_USER", "")
    pwd = get_secret("SMTP_PASS", "")
    frm = get_secret("SMTP_FROM", user)
    name = get_secret("SMTP_FROM_NAME", "Canada CV Maroc")
    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = formataddr((name, frm))
        msg["To"] = to
        msg.set_content(body)
        with smtplib.SMTP(host, port, timeout=20) as s:
            s.starttls()
            if user:
                s.login(user, pwd)
            s.send_message(msg)
        return True, ""
    except Exception as exc:
        return False, str(exc)


# --------------------------------------------------------------------------- #
# Page config (must be first Streamlit call)
# --------------------------------------------------------------------------- #
st.set_page_config(page_title="Canada CV Maroc", page_icon="🍁", layout="wide")

inject_fonts()

# --------------------------------------------------------------------------- #
# UI styling
# --------------------------------------------------------------------------- #
lang = st.session_state.lang

# RTL support
if is_rtl(lang):
    st.markdown("<style>body{direction:rtl;text-align:right;}</style>", unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Sidebar: language + navigation
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.session_state.lang = st.selectbox("Language / Langue / اللغة", list(LANGS.keys()),
                                         index=list(LANGS.keys()).index(st.session_state.lang),
                                         format_func=lambda x: LANGS[x])
    lang = st.session_state.lang
    st.markdown("---")
    page = st.radio("Navigation", [t("home", lang), t("admin", lang)], index=0)
    st.markdown("---")
    st.caption("v%s" % APP_VERSION)

# --------------------------------------------------------------------------- #
# Home page
# --------------------------------------------------------------------------- #
if page == t("home", lang):
    settings = site["settings"]
    st.markdown("### %s" % settings.get("brandName", "Canada CV Maroc"))
    st.markdown("**%s**" % t("hero_title", lang))
    st.caption(settings.get("heroBadge", ""))
    st.markdown(settings.get("paymentNote", ""))

    # WhatsApp button
    wa = whatsapp_link(settings)
    st.link_button("WhatsApp %s" % settings.get("whatsappDisplay", ""), wa)

    st.divider()
    # Offers
    st.subheader("Packs / Offres / العروض")
    cols = st.columns(len(site.get("offers", [])))
    for i, offer in enumerate(site.get("offers", [])):
        with cols[i]:
            st.markdown("#### %s" % offer.get("name", ""))
            st.markdown("**%s %s**" % (offer.get("price", ""), offer.get("currency", "DH")))
            if offer.get("ribbon"):
                st.caption(offer["ribbon"])
            for f in offer.get("features", []):
                st.markdown("- %s" % f)
            if st.button(offer.get("cta", "Choose"), key="cta_%s" % i):
                st.info("Contact us on WhatsApp to order.")

    st.divider()
    # Request form
    st.subheader(t("request_title", lang))
    use_cv = st.checkbox(t("way_cv", lang), key="req_use_cv")
    use_ats = st.checkbox(t("way_ats", lang), key="req_use_ats")
    st.caption(t("way_hint", lang))
    with st.form("request_form"):
        name = st.text_input(t("name", lang))
        email = st.text_input(t("email", lang))
        phone = st.text_input(t("phone", lang))
        cv_file = None
        ats = {}
        if use_cv:
            cv_file = st.file_uploader(t("cv", lang), type=["pdf", "doc", "docx"])
        if use_ats:
            ats = {
                "jobTitle": st.text_input(t("ats_job", lang)).strip(),
                "education": st.text_input(t("ats_education", lang)).strip(),
                "experience": st.text_input(t("ats_experience", lang)).strip(),
                "skills": st.text_input(t("ats_skills", lang)).strip(),
                "languages": st.text_input(t("ats_languages", lang)).strip(),
            }
        submitted = st.form_submit_button(t("submit", lang), disabled=not (use_cv or use_ats))
        if submitted:
            if len(name.strip()) < 2:
                st.error("Write your full name.")
            elif not EMAIL_RE.match(email.strip().lower()):
                st.error("Write a valid email address.")
            elif not use_cv and not use_ats:
                st.error(t("need_way", lang))
            elif use_ats and (not ats.get("jobTitle") or not ats.get("education") or not ats.get("experience") or not ats.get("skills")):
                st.error(t("need_ats", lang))
            elif use_cv and cv_file is None:
                st.error("Upload your CV file.")
            else:
                digits = "".join(ch for ch in phone if ch.isdigit())
                if len(digits) < 6 or len(digits) > 20:
                    st.error("Write a valid phone number.")
                else:
                    col = mongo_collection(MONGO_COLLECTION)
                    if col is None:
                        st.error("The database is not available. Try again later.")
                    else:
                        import base64 as _b64
                        build_ok = True
                        data_bytes = None
                        if use_cv:
                            data_bytes = cv_file.read()
                            if len(data_bytes) > CV_MAX_BYTES:
                                st.error("The CV file is too big (4 MB maximum).")
                                build_ok = False
                        if build_ok:
                            doc = {
                                "createdAt": now_iso(),
                                "name": name.strip(),
                                "email": email.strip().lower(),
                                "phone": phone.strip(),
                                "language": lang,
                                "ip": st.context.ip_address,
                                "userAgent": "",
                            }
                            if use_cv:
                                doc["cv"] = {
                                    "filename": cv_file.name,
                                    "contentType": cv_file.type or "application/octet-stream",
                                    "size": len(data_bytes),
                                    "sha256": hashlib.sha256(data_bytes).hexdigest(),
                                    "data": _b64.b64encode(data_bytes).decode("ascii"),
                                }
                            if use_ats:
                                doc["ats"] = ats
                            try:
                                res = col.insert_one(doc)
                                st.success("Request sent. We will contact you on WhatsApp.")
                            except Exception as exc:
                                st.error("The database is not available. Try again later.")

    st.divider()
    st.caption("%s  v%s  · visits: %d" % (settings.get("copyright", "© 2026 Canada CV Maroc"), APP_VERSION, visit_count()))

# --------------------------------------------------------------------------- #
# Admin page
# --------------------------------------------------------------------------- #
else:
    st.subheader(t("admin", lang))
    if not st.session_state.admin_auth:
        with st.form("login_form"):
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.form_submit_button(t("login", lang)):
                sec = site.get("security", {})
                if u == sec.get("username") and hmac.compare_digest(hash_password(p, sec.get("salt", "")), sec.get("passwordHash", "")):
                    st.session_state.admin_auth = True
                    st.rerun()
                else:
                    st.error("Wrong username or password.")
        st.stop()

    # Logout
    if st.button(t("logout", lang)):
        st.session_state.admin_auth = False
        st.rerun()

    tabs = st.tabs(["Dashboard", "Settings", "Offers", "Emails", "Requests"])

    # ---- Dashboard ----
    with tabs[0]:
        st.markdown("#### Statistics")
        visits = mongo_collection("visits")
        reqs = mongo_collection(MONGO_COLLECTION)
        vcount = visits.count_documents({}) if visits is not None else 0
        rcount = reqs.count_documents({}) if reqs is not None else 0
        emails_log = site.get("emails", {}).get("log", [])
        st.metric("Visits", vcount)
        st.metric("Requests", rcount)
        st.metric("Emails sent", len(emails_log))

        # per-day chart
        try:
            vdocs = list(visits.find()) if visits is not None else []
            rdocs = list(reqs.find()) if reqs is not None else []
            days = []
            today = datetime.utcnow().date()
            for i in range(13, -1, -1):
                days.append((today - timedelta(days=i)).isoformat())
            vper = {d: 0 for d in days}
            rper = {d: 0 for d in days}
            for d in vdocs:
                day = str(d.get("createdAt", ""))[:10]
                if day in vper:
                    vper[day] += 1
            for d in rdocs:
                day = str(d.get("createdAt", ""))[:10]
                if day in rper:
                    rper[day] += 1
            df = pd.DataFrame({"date": days, "visits": [vper[d] for d in days], "requests": [rper[d] for d in days]})
            st.line_chart(df.set_index("date"))
        except Exception as exc:
            st.caption("Chart unavailable: %s" % exc)

    # ---- Settings ----
    with tabs[1]:
        settings = site["settings"]
        with st.form("settings_form"):
            new = {}
            for key in SETTINGS_KEYS:
                new[key] = st.text_input(key, value=settings.get(key, ""))
            if st.form_submit_button("Save settings"):
                for key in SETTINGS_KEYS:
                    settings[key] = new[key].strip() or settings.get(key, "")
                # sanitize whatsapp digits
                settings["whatsappDigits"] = "".join(ch for ch in settings["whatsappDigits"] if ch.isdigit())
                site["settings"] = settings
                st.session_state.site = site
                if save_site(site):
                    st.success("Saved.")
                else:
                    st.error("Could not save.")

    # ---- Offers ----
    with tabs[2]:
        offers = site.get("offers", [])
        st.write("Edit offers (up to 6).")
        new_offers = []
        for i, o in enumerate(offers):
            with st.expander(o.get("name", "Offer %d" % (i + 1)), expanded=False):
                name = st.text_input("Name", value=o.get("name", ""), key="on_%d" % i)
                price = st.text_input("Price", value=o.get("price", ""), key="op_%d" % i)
                currency = st.text_input("Currency", value=o.get("currency", "DH"), key="oc_%d" % i)
                ribbon = st.text_input("Ribbon", value=o.get("ribbon", ""), key="or_%d" % i)
                featured = st.checkbox("Featured", value=bool(o.get("featured", False)), key="of_%d" % i)
                cta = st.text_input("CTA", value=o.get("cta", ""), key="octa_%d" % i)
                features_text = st.text_area("Features (one per line)", value="\n".join(o.get("features", [])), key="ofeat_%d" % i)
                features = [f.strip() for f in features_text.splitlines() if f.strip()]
                new_offers.append({
                    "id": o.get("id", "offer-%d" % (i + 1)),
                    "name": name.strip() or o.get("name", ""),
                    "price": price.strip() or o.get("price", ""),
                    "currency": currency.strip() or "DH",
                    "ribbon": ribbon.strip(),
                    "featured": featured,
                    "cta": cta.strip() or o.get("cta", ""),
                    "features": features[:12],
                })
        if st.button("Save offers"):
            site["offers"] = new_offers
            st.session_state.site = site
            if save_site(site):
                st.success("Saved.")
            else:
                st.error("Could not save.")
        if st.button("Add offer"):
            offers.append({"id": "offer-%d" % (len(offers) + 1), "name": "New offer", "price": "0", "currency": "DH",
                           "ribbon": "", "featured": False, "cta": "Choose", "features": []})
            site["offers"] = offers
            st.session_state.site = site
            save_site(site)
            st.rerun()

    # ---- Emails ----
    with tabs[3]:
        emails = site.get("emails", {"templates": [], "contacts": [], "log": []})
        st.markdown("##### Templates")
        templates = emails.get("templates", [])
        for i, tpl in enumerate(templates):
            with st.expander(tpl.get("name", "Template"), expanded=False):
                tpl["name"] = st.text_input("Name", value=tpl.get("name", ""), key="tname_%d" % i)
                tpl["subject"] = st.text_input("Subject", value=tpl.get("subject", ""), key="tsubj_%d" % i)
                tpl["body"] = st.text_area("Body", value=tpl.get("body", ""), key="tbody_%d" % i, height=120)
        if st.button("Save templates"):
            emails["templates"] = templates
            site["emails"] = emails
            st.session_state.site = site
            if save_site(site):
                st.success("Saved.")
            else:
                st.error("Could not save.")

        st.markdown("##### Contacts")
        contacts = emails.get("contacts", [])
        st.write("%d contacts" % len(contacts))
        with st.form("add_contact"):
            cname = st.text_input("Name")
            cemail = st.text_input("Email")
            cnote = st.text_input("Note")
            if st.form_submit_button("Add contact"):
                if "@" in cemail:
                    contacts.append({"id": "c-%d" % (len(contacts) + 1), "email": cemail.strip().lower(),
                                     "name": cname.strip(), "note": cnote.strip(), "added": now_iso()})
                    emails["contacts"] = contacts
                    site["emails"] = emails
                    st.session_state.site = site
                    save_site(site)
                    st.rerun()

        st.markdown("##### Send email")
        if templates:
            tpl_names = [t.get("name", "") for t in templates]
            sel = st.selectbox("Template", tpl_names)
            tpl = templates[tpl_names.index(sel)] if sel in tpl_names else None
            to_list = st.text_input("To (comma separated)", value="")
            if st.button("Send") and tpl:
                recipients = [x.strip() for x in to_list.split(",") if x.strip()]
                ok_count = 0
                for rcpt in recipients:
                    ok, err = send_email_smtp(rcpt, tpl.get("subject", ""), tpl.get("body", ""))
                    if ok:
                        ok_count += 1
                    emails.setdefault("log", []).insert(0, {"at": now_iso(), "to": rcpt, "subject": tpl.get("subject", ""),
                                                           "ok": ok, "error": err})
                site["emails"] = emails
                st.session_state.site = site
                save_site(site)
                st.success("Sent %d of %d." % (ok_count, len(recipients)))

        st.markdown("##### Log")
        for entry in emails.get("log", [])[:20]:
            st.caption("%s → %s — %s %s" % (entry.get("at", ""), entry.get("to", ""), entry.get("subject", ""),
                                            "✓" if entry.get("ok") else "✗ " + entry.get("error", "")))

    # ---- Requests ----
    with tabs[4]:
        rlist = requests_list()
        st.write("%d requests" % len(rlist))
        for r in rlist:
            with st.expander("%s — %s" % (r.get("name", ""), r.get("createdAt", "")), expanded=False):
                st.write("Email: %s" % r.get("email", ""))
                st.write("Phone: %s" % r.get("phone", ""))
                st.write("Language: %s" % r.get("language", ""))
                cv = r.get("cv", {})
                if cv:
                    st.write("CV: %s (%d bytes)" % (cv.get("filename", ""), cv.get("size", 0)))
                    if cv.get("data"):
                        try:
                            b = base64.b64decode(cv["data"])
                            st.download_button("Download CV", data=b, file_name=cv.get("filename", "cv.pdf"),
                                               mime=cv.get("contentType", "application/octet-stream"), key="dl_%s" % str(r.get("_id")))
                        except Exception:
                            pass
                ats = r.get("ats", {})
                if ats:
                    st.write("Target job: %s" % ats.get("jobTitle", ""))
                    st.write("Education: %s" % ats.get("education", ""))
                    st.write("Experience: %s" % ats.get("experience", ""))
                    st.write("Skills: %s" % ats.get("skills", ""))
                    st.write("Languages: %s" % ats.get("languages", ""))
                if st.button("Delete", key="del_%s" % str(r.get("_id"))):
                    col = mongo_collection(MONGO_COLLECTION)
                    if col is not None:
                        try:
                            col.delete_one({"_id": r["_id"]})
                            st.rerun()
                        except Exception:
                            st.error("Could not delete.")
