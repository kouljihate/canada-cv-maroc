# -*- coding: utf-8 -*-
"""Generate ATS CV, cover letter and recommendation letter (French).

Each document is built twice:
- a plain-text preview for the admin screen,
- a simple .docx file (Calibri, one column, no photo, no table) for the client.
Only the admin uses these functions. Clients only download finished documents.
"""

from __future__ import annotations

import re
import unicodedata
from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

FONT = "Calibri"


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-")
    return text or "client"


def lines(value) -> list[str]:
    """Accept a list or a multi-line text and return clean non-empty lines."""
    if isinstance(value, (list, tuple)):
        raw = list(value)
    else:
        raw = (value or "").splitlines()
    out = []
    for line in raw:
        line = str(line).strip().lstrip("•-–—* ").strip()
        if line:
            out.append(line)
    return out


# ---------------------------------------------------------------------------
# DOCX helpers
# ---------------------------------------------------------------------------

def _new_doc() -> Document:
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(1.6)
        section.bottom_margin = Cm(1.6)
        section.left_margin = Cm(1.8)
        section.right_margin = Cm(1.8)
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    fmt = style.paragraph_format
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(3)
    fmt.line_spacing = 1.08
    return doc


def _p(doc, text="", *, size=None, bold=False, italic=False, align=None, before=None, after=None):
    p = doc.add_paragraph()
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if before is not None:
        p.paragraph_format.space_before = Pt(before)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        if size:
            run.font.size = Pt(size)
        run.font.name = FONT
    return p


def _heading(doc, text):
    return _p(doc, text.upper(), size=11.5, bold=True, before=9, after=3)


def _to_bytes(doc) -> bytes:
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _contact_line(data: dict) -> str:
    return " | ".join(
        x for x in (
            (data.get("city") or "").strip(),
            (data.get("phone") or "").strip(),
            (data.get("email") or "").strip(),
        ) if x
    )


# ---------------------------------------------------------------------------
# CV (ATS: plain, one column, no photo, no date of birth, no marital status)
# ---------------------------------------------------------------------------

def cv_text(data: dict) -> str:
    out = []
    out.append((data.get("full_name") or "").strip() or "[NOM COMPLET]")
    contact = _contact_line(data)
    if contact:
        out.append(contact)
    out.append("")
    out.append("PROFIL PROFESSIONNEL")
    out.append("\n".join(lines(data.get("profile")) or ["[Profil professionnel]"]))
    out.append("")
    out.append("COMPÉTENCES CLÉS")
    out.extend(f"• {s}" for s in (lines(data.get("skills")) or ["[Compétence]"]))
    out.append("")
    out.append("EXPÉRIENCE PROFESSIONNELLE")
    jobs = [j for j in data.get("jobs", []) if any((j.get(k) or "").strip() for k in ("title", "company", "dates", "bullets"))]
    if not jobs:
        jobs = [{"title": "[Intitulé du poste]", "company": "[Entreprise], [Ville]", "dates": "[MM/AAAA] – [MM/AAAA]", "bullets": ["[Action + chiffre + résultat]"]}]
    for job in jobs:
        head = f"{(job.get('title') or '').strip()} — {(job.get('company') or '').strip()}".strip(" —") or "[Poste]"
        out.append(head)
        if (job.get("dates") or "").strip():
            out.append(job["dates"].strip())
        out.extend(f"• {b}" for b in lines(job.get("bullets")))
        out.append("")
    out.append("FORMATION")
    out.extend(lines(data.get("education")) or ["[Diplôme] — [Établissement], [Ville] — [Année]"])
    out.append("")
    out.append("LANGUES")
    out.extend(f"• {x}" for x in (lines(data.get("languages")) or ["Arabe : langue maternelle"]))
    return "\n".join(out).strip() + "\n"


def build_cv_bytes(data: dict) -> bytes:
    doc = _new_doc()
    _p(doc, (data.get("full_name") or "").strip() or "[NOM COMPLET]", size=17, bold=True, align="center", after=2)
    contact = _contact_line(data)
    if contact:
        _p(doc, contact, size=10, align="center", after=8)

    _heading(doc, "Profil professionnel")
    for para in lines(data.get("profile")) or ["[Profil professionnel]"]:
        _p(doc, para, align="justify")

    _heading(doc, "Compétences clés")
    for skill in lines(data.get("skills")) or ["[Compétence]"]:
        _p(doc, f"• {skill}")

    _heading(doc, "Expérience professionnelle")
    jobs = [j for j in data.get("jobs", []) if any((j.get(k) or "").strip() for k in ("title", "company", "dates", "bullets"))]
    if not jobs:
        jobs = [{"title": "[Intitulé du poste]", "company": "[Entreprise], [Ville]", "dates": "[MM/AAAA] – [MM/AAAA]", "bullets": ["[Action + chiffre + résultat]"]}]
    for job in jobs:
        head = f"{(job.get('title') or '').strip()} — {(job.get('company') or '').strip()}".strip(" —") or "[Poste]"
        _p(doc, head, bold=True, before=5, after=1)
        if (job.get("dates") or "").strip():
            _p(doc, job["dates"].strip(), italic=True, after=1)
        for bullet in lines(job.get("bullets")):
            _p(doc, f"• {bullet}")

    _heading(doc, "Formation")
    for edu in lines(data.get("education")) or ["[Diplôme] — [Établissement], [Ville] — [Année]"]:
        _p(doc, edu)

    _heading(doc, "Langues")
    for lang in lines(data.get("languages")) or ["Arabe : langue maternelle"]:
        _p(doc, f"• {lang}")
    return _to_bytes(doc)


def cv_filename(data: dict) -> str:
    return f"CV-{slugify(data.get('full_name', ''))}.docx"


# ---------------------------------------------------------------------------
# Cover letter (lettre de motivation)
# ---------------------------------------------------------------------------

def cover_text(data: dict) -> str:
    out = []
    out.append((data.get("full_name") or "").strip() or "[Nom complet]")
    contact = _contact_line(data)
    if contact:
        out.append(contact)
    for key in ("recipient", "company", "company_city"):
        if (data.get(key) or "").strip():
            out.append(data[key].strip())
    if (data.get("place_date") or "").strip():
        out.append(data["place_date"].strip())
    out.append("")
    if (data.get("subject") or "").strip():
        out.append(f"Objet : {data['subject'].strip()}")
    out.append("")
    out.append((data.get("greeting") or "").strip() or "Madame, Monsieur,")
    out.append("")
    for para in lines(data.get("body")) or ["[Corps de la lettre]"]:
        out.append(para)
        out.append("")
    out.append((data.get("closing") or "").strip() or "Cordialement,")
    out.append((data.get("full_name") or "").strip() or "[Nom complet]")
    return "\n".join(out).strip() + "\n"


def build_cover_bytes(data: dict) -> bytes:
    doc = _new_doc()
    name = (data.get("full_name") or "").strip() or "[Nom complet]"
    _p(doc, name, bold=True, size=12, after=1)
    contact = _contact_line(data)
    if contact:
        _p(doc, contact, size=10, after=10)

    recipient = [x.strip() for x in (data.get("recipient"), data.get("company"), data.get("company_city")) if (x or "").strip()]
    for item in recipient:
        _p(doc, item, after=1)
    if recipient:
        _p(doc, "", after=6)

    if (data.get("place_date") or "").strip():
        _p(doc, data["place_date"].strip(), align="right", after=10)
    if (data.get("subject") or "").strip():
        _p(doc, f"Objet : {data['subject'].strip()}", bold=True, after=10)

    greeting = (data.get("greeting") or "").strip() or "Madame, Monsieur,"
    _p(doc, greeting, after=8)
    for para in lines(data.get("body")) or ["[Corps de la lettre]"]:
        _p(doc, para, align="justify", after=8)

    closing = (data.get("closing") or "").strip() or "Cordialement,"
    _p(doc, closing, before=8, after=18)
    _p(doc, name, bold=True)
    return _to_bytes(doc)


def cover_filename(data: dict) -> str:
    return f"Lettre-motivation-{slugify(data.get('full_name', ''))}.docx"


# ---------------------------------------------------------------------------
# Recommendation letter (lettre de recommandation)
# ---------------------------------------------------------------------------

def recommendation_text(data: dict) -> str:
    out = []
    author = (data.get("author_name") or "").strip() or "[Nom du signataire]"
    out.append(author)
    for key in ("author_title", "organization", "author_contact"):
        if (data.get(key) or "").strip():
            out.append(data[key].strip())
    if (data.get("place_date") or "").strip():
        out.append(data["place_date"].strip())
    out.append("")
    out.append("LETTRE DE RECOMMANDATION")
    if (data.get("candidate_name") or "").strip():
        out.append(f"Objet : Recommandation de {data['candidate_name'].strip()}")
    out.append("")
    out.append((data.get("greeting") or "").strip() or "Madame, Monsieur,")
    out.append("")
    for para in lines(data.get("body")) or ["[Texte de la lettre]"]:
        out.append(para)
        out.append("")
    out.append((data.get("closing") or "").strip() or "Cordialement,")
    out.append(author)
    if (data.get("author_title") or "").strip():
        out.append(data["author_title"].strip())
    return "\n".join(out).strip() + "\n"


def build_recommendation_bytes(data: dict) -> bytes:
    doc = _new_doc()
    author = (data.get("author_name") or "").strip() or "[Nom du signataire]"
    _p(doc, author, bold=True, size=12, after=1)
    for key in ("author_title", "organization", "author_contact"):
        if (data.get(key) or "").strip():
            _p(doc, data[key].strip(), size=10, after=1)
    _p(doc, "", after=6)

    if (data.get("place_date") or "").strip():
        _p(doc, data["place_date"].strip(), align="right", after=10)
    _p(doc, "LETTRE DE RECOMMANDATION", size=13, bold=True, align="center", after=10)
    candidate = (data.get("candidate_name") or "").strip()
    if candidate:
        _p(doc, f"Objet : Recommandation de {candidate}", bold=True, after=10)

    greeting = (data.get("greeting") or "").strip() or "Madame, Monsieur,"
    _p(doc, greeting, after=8)
    for para in lines(data.get("body")) or ["[Texte de la lettre]"]:
        _p(doc, para, align="justify", after=8)

    closing = (data.get("closing") or "").strip() or "Cordialement,"
    _p(doc, closing, before=8, after=18)
    _p(doc, author, bold=True, after=1)
    if (data.get("author_title") or "").strip():
        _p(doc, data["author_title"].strip(), size=10)
    return _to_bytes(doc)


def recommendation_filename(data: dict) -> str:
    return f"Lettre-recommandation-{slugify(data.get('candidate_name') or data.get('author_name') or '')}.docx"
