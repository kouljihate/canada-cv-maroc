# -*- coding: utf-8 -*-
"""Streamlit toolkit: Canada CV service for Morocco (Facebook Ads + WhatsApp + ATS CV)."""

from pathlib import Path

import streamlit as st

import content

ROOT = Path(__file__).parent
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()

st.set_page_config(
    page_title="Canada CV Maroc — Toolkit",
    page_icon="🍁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# RTL styling for containers whose key starts with "rtl_".
st.markdown(
    """
<style>
[class*="st-key-rtl_"] pre,
[class*="st-key-rtl_"] code {
    direction: rtl;
    text-align: right;
    unicode-bidi: plaintext;
    white-space: pre-wrap;
    font-family: "Segoe UI", Tahoma, "Noto Naskh Arabic", sans-serif;
    font-size: 0.95rem;
    line-height: 1.75;
}
[class*="st-key-rtl_"] p,
[class*="st-key-rtl_"] li {
    direction: rtl;
    text-align: right;
    unicode-bidi: plaintext;
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def rtl_code(text: str, key: str) -> None:
    with st.container(key=f"rtl_{key}"):
        st.code(text, language=None)


def rtl_md(text: str, key: str) -> None:
    with st.container(key=f"rtl_{key}"):
        st.markdown(text)


def download_txt(label: str, filename: str, text: str, key: str) -> None:
    st.download_button(
        label,
        data=text.encode("utf-8"),
        file_name=filename,
        mime="text/plain; charset=utf-8",
        key=key,
    )


def _bullets(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join("• " + ln.lstrip("•-– ").strip() for ln in lines)


def build_cv(d: dict) -> str:
    parts = []
    parts.append(d["full_name"].strip() or "[NOM COMPLET]")
    contact = " | ".join(
        x for x in (d["city"].strip(), d["phone"].strip(), d["email"].strip()) if x
    )
    parts.append(contact)
    parts.append("")
    parts.append("PROFIL PROFESSIONNEL")
    parts.append(d["profile"].strip() or "[3 lignes de profil]")
    parts.append("")
    parts.append("COMPÉTENCES CLÉS")
    parts.append(_bullets(d["skills"]) or "• [Compétence]")
    parts.append("")
    parts.append("EXPÉRIENCE PROFESSIONNELLE")
    for job in d["jobs"]:
        if not any(job[k].strip() for k in ("title", "company", "dates", "bullets")):
            continue
        parts.append(f"{job['title'].strip()} — {job['company'].strip()}".strip(" —"))
        if job["dates"].strip():
            parts.append(job["dates"].strip())
        if job["bullets"].strip():
            parts.append(_bullets(job["bullets"]))
        parts.append("")
    parts.append("FORMATION")
    parts.append(d["education"].strip() or "[Diplôme — Établissement, Ville — Année]")
    parts.append("")
    parts.append("LANGUES")
    parts.append(_bullets(d["languages"]) or "• Arabe : langue maternelle")
    return "\n".join(parts).strip() + "\n"


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

PAGES = [
    "Overview",
    "1 · Business plan",
    "2 · CV template + example",
    "3 · Facebook ads (5)",
    "4 · WhatsApp automation",
    "5 · My answers",
]

with st.sidebar:
    st.title(f"🍁 {content.BRAND_NAME}")
    st.caption(f"Toolkit v{VERSION} · FR / Darija")
    page = st.radio("Navigation", PAGES, label_visibility="collapsed")
    st.divider()
    st.markdown(
        f"**WhatsApp:** {content.WHATSAPP_NUMBER}  \n"
        f"**Link:** {content.WHATSAPP_LINK}  \n"
        f"**Target:** {content.TARGET_AREA}  \n"
        f"**Ads budget:** {content.ADS_BUDGET}"
    )
    if not content.NUMBER_IS_COMPLETE:
        st.error(
            "The WhatsApp number is missing 2 digits. "
            "Fix WHATSAPP_NUMBER in content.py.",
            icon="🚨",
        )
    st.warning(
        "Never promise a visa, a work contract or a job. Say: "
        "« We send your CV to 200 companies and increase your chances. »",
        icon="⚠️",
    )
    st.caption(
        "Placeholders: [RIB CIH], [RIB ATTIJARI], [رقم الهاتف], "
        "[رقم Orange Money], [LINK HERE], [الاسم]."
    )

# ---------------------------------------------------------------------------
# Overview
# ---------------------------------------------------------------------------

if page == PAGES[0]:
    st.title("Ready-to-paste kit for a Canada CV service in Morocco")
    st.caption(
        "Facebook + WhatsApp + Canadian ATS CV. Client texts are in Darija. "
        "The CV and the cover letter are in French."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Basic", "149 DH")
    c2.metric("Gold — best-seller", "349 DH")
    c3.metric("VIP", "599 DH")
    c4.metric("Ads budget — month 1", content.ADS_BUDGET)

    st.subheader("The offer")
    st.markdown(
        f"""
| Pack | Price | What the client gets |
|---|---|---|
| **Basic** | 149 DH | Canadian ATS CV in French (1 page) |
| **Gold** ⭐ | 349 DH | CV + Lettre de motivation + CV sent to 200+ Canadian companies |
| **VIP** | 599 DH | Gold + personal follow-up + 30-day edits + interview tips |

- **Working page name:** {content.BRAND_NAME} (Facebook Page not created yet)
- **WhatsApp:** {content.WHATSAPP_NUMBER} → {content.WHATSAPP_LINK}
- **Payment:** {content.PAYMENT_METHODS_SHORT}
- **Target:** {content.TARGET_AREA}
- **Proof:** real screenshots only (CV, WhatsApp thank-you messages, receipts). No fake numbers.
- **Jobs:** construction, hospitality, driving, nursing, general trades
- **Language rule:** client texts = Darija · CV + letter = French · no photo, no date of birth, no marital status
"""
    )
    if not content.NUMBER_IS_COMPLETE:
        st.error(
            f"« {content.WHATSAPP_NUMBER} » has 7 digits after +212. "
            "A Moroccan mobile number has 9. Add the 2 missing digits in "
            "content.py → WHATSAPP_NUMBER before you run ads.",
            icon="🚨",
        )

    st.subheader("Compliance line — use it everywhere")
    st.success(
        "« We send your CV to 200 companies and increase your chances. » "
        "— never: visa, work contract or job guaranteed."
    )
    st.info(
        "Open a tab in the left menu. Every block has a copy button "
        "(top-right of the box) and a download button."
    )

# ---------------------------------------------------------------------------
# 1 · Business plan
# ---------------------------------------------------------------------------

elif page == PAGES[1]:
    st.title("1 · Business plan (1 page)")
    st.markdown(content.BUSINESS_PLAN)
    download_txt(
        "⬇ Download business plan (.txt)",
        "business-plan.txt",
        content.BUSINESS_PLAN,
        "dl_bp",
    )

# ---------------------------------------------------------------------------
# 2 · CV template + example
# ---------------------------------------------------------------------------

elif page == PAGES[2]:
    st.title("2 · Canadian CV template + example")
    st.caption(
        "French · ATS-friendly · no photo, no date of birth, no marital status"
    )
    tab_template, tab_example, tab_letter, tab_rules, tab_fill = st.tabs(
        [
            "Template (FR)",
            "Example — Électricien, Agadir",
            "Lettre de motivation (15 lignes)",
            "ATS rules",
            "Fill the template",
        ]
    )

    with tab_template:
        st.code(content.CV_TEMPLATE, language=None)
        download_txt(
            "⬇ Download template (.txt)",
            "cv-template-canada-fr.txt",
            content.CV_TEMPLATE,
            "dl_tpl",
        )

    with tab_example:
        st.code(content.CV_EXAMPLE, language=None)
        download_txt(
            "⬇ Download example (.txt)",
            "cv-example-electricien-agadir.txt",
            content.CV_EXAMPLE,
            "dl_ex",
        )

    with tab_letter:
        st.code(content.COVER_LETTER, language=None)
        download_txt(
            "⬇ Download cover letter (.txt)",
            "cover-letter-electricien-fr.txt",
            content.COVER_LETTER,
            "dl_let",
        )

    with tab_rules:
        st.markdown(content.CV_RULES)

    with tab_fill:
        st.caption(
            "Fill the fields and click Generate. The result is plain ATS text in French."
        )
        with st.form("cv_form"):
            col1, col2 = st.columns(2)
            full_name = col1.text_input("Full name", placeholder="Youssef El Amrani")
            city = col2.text_input("City, Morocco", placeholder="Agadir, Maroc")
            phone = col1.text_input("Phone (WhatsApp)", placeholder="+212 6 12 34 56 78")
            email = col2.text_input("Email", placeholder="youssef@email.com")
            profile = st.text_area(
                "Profil professionnel (3 lines)",
                height=100,
                placeholder=(
                    "Électricien de construction avec 3 ans d'expérience...\n"
                    "Installé plus de 400 points électriques...\n"
                    "Disponible pour le Canada, mobile, permis B."
                ),
            )
            skills = st.text_area(
                "Compétences clés (8 lines, one per line)",
                height=160,
                placeholder=(
                    "Installation de câblage électrique\n"
                    "Lecture de plans et de schémas électriques\n"
                    "..."
                ),
            )

            st.markdown("**Expérience 1**")
            j1_title = st.text_input("Job 1 — title", placeholder="Électricien de chantier")
            j1_company = st.text_input("Job 1 — company, city", placeholder="Bâtiment Atlas, Agadir")
            j1_dates = st.text_input("Job 1 — dates", placeholder="2023 – 2025")
            j1_bullets = st.text_area(
                "Job 1 — 3 bullets (one per line)",
                height=100,
                placeholder=(
                    "Installé plus de 400 points électriques sur 12 chantiers.\n"
                    "Posé et raccordé 50 panneaux électriques.\n"
                    "Réduit les retouches de fin de chantier de 20 %."
                ),
            )

            st.markdown("**Expérience 2 (optional)**")
            j2_title = st.text_input("Job 2 — title")
            j2_company = st.text_input("Job 2 — company, city")
            j2_dates = st.text_input("Job 2 — dates")
            j2_bullets = st.text_area("Job 2 — 3 bullets (one per line)", height=100)

            education = st.text_area(
                "Formation (one per line)",
                placeholder="Diplôme de Technicien Spécialisé en Électricité de Bâtiment — OFPPT, Agadir — 2021",
            )
            languages = st.text_area(
                "Langues (one per line)",
                placeholder="Arabe : langue maternelle\nFrançais : courant\nAnglais : intermédiaire",
            )
            submitted = st.form_submit_button("Generate CV text")

        if submitted:
            st.session_state["cv_text"] = build_cv(
                {
                    "full_name": full_name,
                    "city": city,
                    "phone": phone,
                    "email": email,
                    "profile": profile,
                    "skills": skills,
                    "education": education,
                    "languages": languages,
                    "jobs": [
                        {
                            "title": j1_title,
                            "company": j1_company,
                            "dates": j1_dates,
                            "bullets": j1_bullets,
                        },
                        {
                            "title": j2_title,
                            "company": j2_company,
                            "dates": j2_dates,
                            "bullets": j2_bullets,
                        },
                    ],
                }
            )

        if "cv_text" in st.session_state:
            st.code(st.session_state["cv_text"], language=None)
            download_txt(
                "⬇ Download my CV (.txt)",
                "cv-canada.txt",
                st.session_state["cv_text"],
                "dl_my_cv",
            )

# ---------------------------------------------------------------------------
# 3 · Facebook ads
# ---------------------------------------------------------------------------

elif page == PAGES[3]:
    st.title("3 · Facebook ads — 5 ads (Darija)")
    st.caption(
        "One ad per job. Hook = first 3 seconds. CTA: send « Canada » on WhatsApp."
    )

    all_ads = []
    for i, ad in enumerate(content.ADS):
        with st.container(border=True):
            st.subheader(f"Ad {i + 1} — {ad['vertical']}")

            st.markdown("**Hook (first 3 seconds)**")
            rtl_md(ad["hook"], f"ad_hook_{i}")

            st.markdown("**Ad text — Darija**")
            rtl_code(ad["text"], f"ad_text_{i}")

            st.markdown(
                "**CTA:** Send **\"Canada\"** on WhatsApp → "
                f"{content.WHATSAPP_NUMBER} (`{content.WHATSAPP_LINK}`)"
            )
            st.markdown(f"**Image / video idea:** {ad['visual']}")
            st.markdown("**Suggested headline**")
            rtl_md(ad["headline"], f"ad_headline_{i}")

        all_ads.append(
            f"AD {i + 1} — {ad['vertical']}\n"
            f"Hook: {ad['hook']}\n\n"
            f"{ad['text']}\n\n"
            f"CTA: Send 'Canada' on WhatsApp {content.WHATSAPP_NUMBER} ({content.WHATSAPP_LINK})\n"
            f"Visual: {ad['visual']}\n"
            f"Headline: {ad['headline']}"
        )

    st.subheader("5 short headlines")
    with st.container(key="rtl_headlines"):
        st.markdown("\n".join(f"- {h}" for h in content.HEADLINES))

    download_txt(
        "⬇ Download all ads (.txt)",
        "facebook-ads-darija.txt",
        "\n\n---\n\n".join(all_ads)
        + "\n\n---\n\nHEADLINES\n"
        + "\n".join(f"{i + 1}. {h}" for i, h in enumerate(content.HEADLINES)),
        "dl_ads",
    )

# ---------------------------------------------------------------------------
# 4 · WhatsApp automation
# ---------------------------------------------------------------------------

elif page == PAGES[4]:
    st.title("4 · WhatsApp Business automation (Darija)")
    st.caption("Short, human, ready to paste. Replace the [PLACEHOLDERS] before you send.")
    st.info(
        "[الاسم] = client name · [RIB CIH] / [RIB ATTIJARI] = your bank RIBs · "
        "[رقم الهاتف] = your Cash Plus / WafaCash phone · "
        "[رقم Orange Money] = your Orange Money number · "
        "[LINK HERE] = your Google Form link."
    )

    all_wa = []
    for i, item in enumerate(content.WHATSAPP):
        with st.container(border=True):
            st.subheader(item["title"])
            st.caption(item["when"])
            rtl_code(item["text"], f"wa_{i}")
        all_wa.append(f"{item['title']}\n({item['when']})\n\n{item['text']}")

    download_txt(
        "⬇ Download all WhatsApp scripts (.txt)",
        "whatsapp-scripts-darija.txt",
        "\n\n---\n\n".join(all_wa),
        "dl_wa",
    )

# ---------------------------------------------------------------------------
# 5 · Three questions
# ---------------------------------------------------------------------------

else:
    st.title("5 · My answers — personalization applied")
    st.caption("Your 3 answers are now inside the app, the ads and the scripts.")
    for i, item in enumerate(content.ANSWERS, 1):
        with st.container(border=True):
            st.markdown(f"**{i}. {item['q']}**")
            st.markdown(item["a"])

    st.subheader("Still needed before you run the ads")
    for item in content.REMAINING:
        st.markdown(f"- {item}")
    st.divider()
    st.caption(f"Toolkit v{VERSION}")
