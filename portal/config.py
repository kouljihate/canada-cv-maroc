# -*- coding: utf-8 -*-
"""Settings for the customer portal (same offer as the website and the toolkit)."""

import os
from urllib.parse import quote

PORTAL_VERSION = "1.13.0"
BRAND_NAME = "Canada CV Maroc"

# Contact (same values as content.py at the project root).
WHATSAPP_NUMBER = "+212 7 11996693"
WHATSAPP_DIGITS = "212711996693"
NUMBER_IS_COMPLETE = len(WHATSAPP_DIGITS) == 12
WHATSAPP_LINK = f"https://wa.me/{WHATSAPP_DIGITS}"

# Public address of this portal (used in WhatsApp messages sent by the admin).
PORTAL_URL = os.getenv("PORTAL_URL", "http://127.0.0.1:8081").rstrip("/")

# Payment details (same placeholders as content.py → PAYMENT_METHODS).
PAYMENT_METHODS = {
    "CIH Bank": "[RIB CIH — 24 chiffres]",
    "Attijari": "[RIB ATTIJARI — 24 chiffres]",
    "Cash Plus": "[الاسم الكامل] — [رقم الهاتف]",
    "WafaCash": "[الاسم الكامل] — [رقم الهاتف]",
    "Orange Money": "[رقم Orange Money]",
}

PACKS = [
    {
        "id": "basic",
        "name": "Basic",
        "price": 149,
        "best": False,
        "desc": {
            "fr": "CV canadien ATS en français (1 page).",
            "ar": "سيرة ذاتية كندية ATS بالفرنسية (صفحة واحدة).",
            "en": "Canadian ATS CV in French (1 page).",
        },
    },
    {
        "id": "gold",
        "name": "Gold",
        "price": 349,
        "best": True,
        "desc": {
            "fr": "CV ATS + lettre de motivation + envoi à 200+ entreprises.",
            "ar": "سيرة ذاتية ATS + رسالة تحفيزية + إرسال إلى أكثر من 200 شركة.",
            "en": "ATS CV + cover letter + sending to 200+ companies.",
        },
    },
    {
        "id": "vip",
        "name": "VIP",
        "price": 599,
        "best": False,
        "desc": {
            "fr": "Gold + suivi personnalisé + retouches 30 jours + préparation entretien.",
            "ar": "Gold + متابعة شخصية + تعديلات لمدة 30 يوماً + تحضير للمقابلة.",
            "en": "Gold + personal follow-up + 30-day edits + interview preparation.",
        },
    },
]
PACK_BY_NAME = {p["name"]: p for p in PACKS}

# Order statuses: client-facing labels in 3 languages.
STATUSES = [
    {"id": "new", "labels": {"fr": "Nouvelle demande", "ar": "طلب جديد", "en": "New request"}},
    {"id": "awaiting_payment", "labels": {"fr": "Paiement en attente", "ar": "في انتظار الدفع", "en": "Awaiting payment"}},
    {"id": "paid", "labels": {"fr": "Paiement confirmé", "ar": "تم تأكيد الدفع", "en": "Payment confirmed"}},
    {"id": "in_progress", "labels": {"fr": "En cours de préparation", "ar": "قيد الإعداد", "en": "In progress"}},
    {"id": "delivered", "labels": {"fr": "Livrée", "ar": "تم التسليم", "en": "Delivered"}},
    {"id": "revision", "labels": {"fr": "Révision", "ar": "مراجعة", "en": "Revision"}},
    {"id": "cancelled", "labels": {"fr": "Annulée", "ar": "ملغاة", "en": "Cancelled"}},
]
STATUS_MAP = {s["id"]: s["labels"] for s in STATUSES}
STATUS_IDS = [s["id"] for s in STATUSES]
# Normal path shown as a progress list in the client area.
PROGRESS = ["new", "awaiting_payment", "paid", "in_progress", "delivered"]

DOC_KINDS = [
    {
        "id": "cv",
        "labels": {"fr": "CV ATS (français)", "ar": "السيرة الذاتية ATS (بالفرنسية)", "en": "ATS CV (French)"},
    },
    {
        "id": "cover",
        "labels": {"fr": "Lettre de motivation", "ar": "رسالة تحفيزية", "en": "Cover letter"},
    },
    {
        "id": "recommendation",
        "labels": {"fr": "Lettre de recommandation", "ar": "رسالة توصية", "en": "Recommendation letter"},
    },
]
DOC_LABELS = {d["id"]: d["labels"] for d in DOC_KINDS}

COMPLIANCE = {
    "fr": "Nous envoyons votre CV à 200 entreprises et augmentons vos chances.",
    "ar": "نرسل سيرتك الذاتية إلى 200 شركة ونزيد من حظوظك.",
    "en": "We send your CV to 200 companies and increase your chances.",
}


def status_label(code: str, lang: str = "fr") -> str:
    labels = STATUS_MAP.get(code, {})
    return labels.get(lang) or labels.get("fr") or code


def pack_desc(pack_name: str, lang: str = "fr") -> str:
    pack = PACK_BY_NAME.get(pack_name)
    if not pack:
        return ""
    return pack["desc"].get(lang) or pack["desc"]["fr"]


def doc_label(kind: str, lang: str = "fr") -> str:
    labels = DOC_LABELS.get(kind, {})
    return labels.get(lang) or labels.get("fr") or kind


def wa_link(phone: str = "", text: str = "") -> str:
    """Build a wa.me link. Empty phone = the business number."""
    digits = "".join(ch for ch in (phone or "") if ch.isdigit())
    if not digits:
        digits = WHATSAPP_DIGITS
    elif digits.startswith("0"):
        digits = "212" + digits[1:]
    elif len(digits) == 9 and digits[0] in "567":
        digits = "212" + digits
    url = f"https://wa.me/{digits}"
    if text:
        url += "?text=" + quote(text)
    return url
