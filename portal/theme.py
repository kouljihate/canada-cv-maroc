# -*- coding: utf-8 -*-
"""Same look as the website: maple theme, Comfortaa + VIP Rawy local fonts."""

import streamlit as st

FONT_FACES = """
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-ext-400-normal.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-400-normal.woff2") format("woff2"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-500-normal.woff2") format("woff2"); font-weight: 500; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-ext-600-normal.woff2") format("woff2"); font-weight: 600; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-600-normal.woff2") format("woff2"); font-weight: 600; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-ext-700-normal.woff2") format("woff2"); font-weight: 700; font-style: normal; font-display: swap; }
@font-face { font-family: "Comfortaa"; src: url("/app/static/fonts/comfortaa-latin-700-normal.woff2") format("woff2"); font-weight: 700; font-style: normal; font-display: swap; }
@font-face { font-family: "VIP Rawy"; src: url("/app/static/fonts/VIPRawy-Regular.ttf") format("truetype"); font-weight: 400; font-style: normal; font-display: swap; }
@font-face { font-family: "VIP Rawy"; src: url("/app/static/fonts/VIPRawy-Bold.otf") format("opentype"); font-weight: 700; font-style: normal; font-display: swap; }
"""

BASE_CSS = """
:root {
  --ccm-red: #C8102E;
  --ccm-red-dark: #9F0C24;
  --ccm-gold: #F2C14E;
  --ccm-ink: #3D332E;
  --ccm-cream: #FFFDF8;
  --ccm-sand: #F6F1E7;
  --ccm-line: #E7DCCB;
}
html, body, .stApp, .stApp * {
  font-family: "Comfortaa", ui-rounded, "Segoe UI", Tahoma, sans-serif;
}
.stApp { background: #FFFDF8; color: #3D332E; }
[data-testid="stHeader"] { background: transparent; height: 2.2rem; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.0rem; padding-bottom: 3rem; max-width: 1060px; }
h1, h2, h3, h4, h5 { color: #3D332E !important; font-weight: 700 !important; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
.stApp button, .stApp input, .stApp textarea, .stApp [data-baseweb="select"] * {
  font-family: "Comfortaa", ui-rounded, "Segoe UI", Tahoma, sans-serif !important;
}

.stButton > button, .stFormSubmitButton > button,
.stDownloadButton > button, .stLinkButton > a {
  border-radius: 0.75rem !important;
  font-weight: 600;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
.stLinkButton > a[kind="primary"] {
  background: #C8102E !important;
  border-color: #C8102E !important;
  color: #FFFDF8 !important;
}
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover,
.stLinkButton > a[kind="primary"]:hover {
  background: #9F0C24 !important;
  border-color: #9F0C24 !important;
}
[data-testid="stForm"] {
  border: 1px solid #E7DCCB;
  border-radius: 1.2rem;
  background: #FFFDF8;
  padding: 1.1rem 1.2rem;
}
[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: #E7DCCB !important;
  border-radius: 1.2rem !important;
  background: #FFFEFB;
}

.ccm-brand { display: flex; align-items: center; gap: 0.7rem; }
.ccm-brand img { width: 2.7rem; height: 2.7rem; }
.ccm-brand .name { font-weight: 700; font-size: 1.28rem; line-height: 1.15; color: #3D332E; }
.ccm-brand .sub { font-size: 0.78rem; color: #7A6A5F; }

.ccm-price { font-size: 1.9rem; font-weight: 700; color: #C8102E; line-height: 1.2; }
.ccm-price small { font-size: 0.9rem; color: #7A6A5F; font-weight: 600; }

.ccm-pill {
  display: inline-block; padding: 0.2rem 0.7rem; border-radius: 999px;
  font-size: 0.8rem; font-weight: 700; border: 1px solid transparent; white-space: nowrap;
}
.status-new { background: #EEF0F3; color: #3D4654; }
.status-awaiting_payment { background: #FFF4D6; color: #7A5600; }
.status-paid { background: #E3EFFF; color: #174F9C; }
.status-in_progress { background: #EFE6FF; color: #553091; }
.status-delivered { background: #E2F6EA; color: #166A3A; }
.status-revision { background: #FFE9D6; color: #8A4310; }
.status-cancelled { background: #FFE1E1; color: #8F1D1D; }
.pill-best { background: #F2C14E; color: #3D2C00; }

.ccm-steps { display: grid; gap: 0.35rem; margin: 0.2rem 0 0.6rem; }
.ccm-step { display: flex; align-items: center; gap: 0.55rem; font-size: 0.95rem; }
.ccm-step.done { color: #166A3A; }
.ccm-step.current { font-weight: 700; color: #C8102E; }
.ccm-step.wait { color: #8A7C71; }

.ccm-thread { display: flex; flex-direction: column; gap: 0.45rem; margin: 0.4rem 0 0.8rem; }
.ccm-msg {
  max-width: 86%; padding: 0.55rem 0.85rem; border-radius: 1rem;
  white-space: pre-wrap; unicode-bidi: plaintext; line-height: 1.55; font-size: 0.93rem;
}
.ccm-msg.client { align-self: flex-end; background: #C8102E; color: #FFFDF8; }
.ccm-msg.admin { align-self: flex-start; background: #F6F1E7; color: #3D332E; border: 1px solid #E7DCCB; }
.ccm-msg-meta { font-size: 0.7rem; opacity: 0.75; margin-bottom: 0.15rem; }
.ccm-pay { background: #F6F1E7; border: 1px solid #E7DCCB; border-radius: 0.9rem; padding: 0.7rem 0.9rem; }
.ccm-pay div { padding: 0.15rem 0; unicode-bidi: plaintext; }
"""

AR_CSS = """
@font-face { font-family: "VIP Rawy AR"; src: url("/app/static/fonts/VIPRawy-Regular.ttf") format("truetype"); font-weight: 400; font-style: normal; font-display: swap; unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+200C-200F, U+FB50-FDFF, U+FE70-FEFF; }
@font-face { font-family: "VIP Rawy AR"; src: url("/app/static/fonts/VIPRawy-Bold.otf") format("opentype"); font-weight: 700; font-style: normal; font-display: swap; unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+200C-200F, U+FB50-FDFF, U+FE70-FEFF; }
.stApp, .stApp *, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
.stApp button, .stApp input, .stApp textarea, .stApp [data-baseweb="select"] *,
[data-baseweb="popover"] * { font-family: "Comfortaa", "VIP Rawy AR", "Segoe UI", Tahoma, sans-serif !important; }
.stApp { direction: rtl; }
.stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
.stApp label, .stApp [data-testid="stMarkdownContainer"] { text-align: right; }
.stApp input, .stApp textarea, .stApp [contenteditable="true"] { direction: rtl; text-align: right; }
.stApp-rtl .ccm-msg { text-align: right; }
"""


def inject(lang: str) -> None:
    css = FONT_FACES + BASE_CSS + (AR_CSS if lang == "ar" else "")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
