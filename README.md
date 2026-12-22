# CV Services — Canada CV Maroc (Streamlit Toolkit + Website)

Project folder: `CV Services`. Ready-to-use sales kit for selling Canadian CV services in Morocco via Facebook Ads + WhatsApp.

- Client-facing texts (ads, WhatsApp) are in **Moroccan Darija**.
- CV and cover letter are in **Canadian French** (ATS-friendly, no photo, no date of birth, no marital status).
- Never promise a visa, a work contract or a job. Official line: **"We send your CV to 200 companies and increase your chances."**

## What is inside

Three parts:

- **`website/`** — public landing page (DaisyUI 5 + Tailwind CSS 4, 5 language modes, local fonts Comfortaa + VIP Rawy) served by `website/server.py` (Python standard library, no pip package), plus a private admin area on `/admin` (offers, settings, emails). See `website/README.md`.
- **Root Streamlit app** — internal toolkit with business plan, CV, ads and WhatsApp scripts.
- **`portal/`** — customer portal (Streamlit + SQLite, Docker on port 8081): public order form, client follow-up with credentials, admin back office. See [Customer portal](#customer-portal-portal).

| Tab | Content |
|---|---|
| Overview | Offer, prices (149 / 349 / 599 DH), target, compliance line |
| 1 · Business plan | 1-page business plan + 30-day launch plan (Facebook + WhatsApp) |
| 2 · CV template + example | Fillable FR CV template, filled example (Construction Electrician, Agadir, OFPPT 2021), 15-line cover letter, ATS rules, CV generator |
| 3 · Facebook ads (5) | Construction, Hospitality, Driving, Nursing, General trades: hook, Darija ad text, CTA, visual idea + 5 headlines |
| 4 · WhatsApp automation | 9 paste-ready Darija messages: welcome, offer, 4 objections, payment, after payment, after delivery |
| 5 · My answers | Your 3 answers (page name, all Morocco, 100 DH budget, payment methods, screenshot proof) + what is still needed |

Every text block has a copy button (top-right of the box) and a download button.

## Customer portal (`portal/`)

Streamlit web app for customers. Same look as the website: maple colors, Comfortaa + VIP Rawy local fonts, logo, Arabic (MSA) / French / English for the client side.

- URL (Docker): `http://127.0.0.1:8081`
- Two phases:
  1. **Public phase (no credentials):** packs, order form, order reference, payment methods, WhatsApp proof button.
  2. **Client phase (credentials):** follow-up only — order status and history, messages, downloads of documents published by the admin, password change.
- **Admin (only you):** orders and status, payment record, create client credentials after payment (username + password, send on WhatsApp), write the CV ATS / cover letter / recommendation letter and export `.docx`, publish documents to the client, reply to messages, change the admin password. CV and letters are written and filled only by the admin.
- **Database:** object `db` (`portal/db.py`, class `Database`, SQLite). Local file `portal/data/cv_services.db`; Docker volume `portal_data`.

Run with Docker:

```bash
cd "CV Services/portal"
cp .env.example .env          # set ADMIN_USERNAME and ADMIN_PASSWORD
PORTAL_URL=http://127.0.0.1:8081 docker compose up -d --build
```

- **Not running now:** the portal container `canada-cv-maroc-portal` (port 8081) was removed from Docker on 2026-12-22. Only the website runs, on port 8080. Portal code, image `canada-cv-maroc-portal:1.19.0` and data volume `portal_portal_data` are kept; the commands above start it again.
- Admin account is created on first start from `ADMIN_USERNAME` / `ADMIN_PASSWORD` (defaults `admin` / `admin123`). Change the password in the admin panel before you publish; the panel shows a warning while the default password is active.
- Edit `portal/config.py` when you have real values: `WHATSAPP_DIGITS` (needs 9 digits after 212), `PAYMENT_METHODS` (RIB / Cash Plus / WafaCash / Orange Money), `PORTAL_URL` (public address used in WhatsApp messages).
- Local run without Docker:

  ```bash
  cd "CV Services/portal"
  python -m pip install -r requirements.txt
  python -m streamlit run app.py
  ```

## Run locally

```bash
cd "CV Services"
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Tested with Python 3.14 and Streamlit 1.57.0. No secrets or API keys are needed.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (already at `https://github.com/kouljihate/canada-cv-maroc`).
2. Go to share.streamlit.io → **New app** → choose `kouljihate/canada-cv-maroc`, branch `main`, main file `app.py`.
3. Click **Deploy**. No secrets to add.

Note: this deploys the internal toolkit only. The customer portal (`portal/app.py`) stores data in a SQLite file, so run it with Docker or on a server that keeps its disk (Streamlit Community Cloud storage is temporary).

## Project structure

```
CV Services/
├── app.py            # Streamlit UI, navigation, CV generator
├── content.py        # All copy: business plan, CV, letter, ads, WhatsApp scripts
├── VERSION           # App version (shown in the sidebar)
├── CHANGELOG.md      # Version history
├── requirements.txt
├── README.md
├── .gitignore
└── website/          # Public landing page + admin area (/admin)
    ├── server.py       # site + admin API (Python standard library)
    ├── index.html
    ├── admin.html      # private admin page (not linked from the home page)
    ├── package.json
    ├── Dockerfile      # python:3.12-slim image
    ├── docker-compose.yml  # docker compose up -d --build -> http://127.0.0.1:8080
    ├── .env.example    # ADMIN_USERNAME, ADMIN_PASSWORD, SMTP_*
    └── static/
        ├── fonts/    # Comfortaa (EN/FR) + VIP Rawy (AR)
        ├── style/    # input.css (source) + output.css (built)
        ├── img/      # logo.svg, favicon.svg, hero.svg
        └── js/       # i18n.js (FR/AR texts) + app.js (language switcher)
portal/               # Customer portal (Streamlit + SQLite)
├── app.py            # public order form + client area + admin back office
├── config.py         # packs, prices, payment methods, statuses, WhatsApp
├── db.py             # database object `db` (class Database, SQLite)
├── docgen.py         # French ATS CV / cover letter / recommendation letter (.docx)
├── i18n.py           # client texts in FR / AR / EN
├── theme.py          # maple theme + local fonts
├── .streamlit/config.toml
├── Dockerfile        # python:3.12-slim image
├── docker-compose.yml  # docker compose up -d --build -> http://127.0.0.1:8081
├── .env.example      # ADMIN_USERNAME, ADMIN_PASSWORD, PORTAL_URL
├── requirements.txt
├── static/           # fonts + logo
└── data/             # local SQLite file (not in git)
```

## Versioning and auto-push workflow

- The version is stored in `VERSION` (SemVer: `MAJOR.MINOR.PATCH`).
- The app reads `VERSION` and shows it in the sidebar and on the questions page.
- On every new prompt / change:

  1. Bump `VERSION`:
     - new content, section or feature → **minor** (+0.1.0)
     - fix, typo or small text change → **patch** (+0.0.1)
     - breaking restructure → **major** (+1.0.0)
  2. Add an entry at the top of `CHANGELOG.md` with the date.
  3. Commit and push to GitHub:

     ```bash
     git add -A
     git commit -m "vX.Y.Z — short description"
     git push
     ```

- Remote: `https://github.com/kouljihate/canada-cv-maroc` (branch `main`).
- `1.0.0` = first release (this build).

## Content rules (hard rules)

1. Never write "we guarantee visa / work contract / job". Write: "We send your CV to 200 companies and increase your chances."
2. CV: no photo, no date of birth, no marital status; simple ATS format (1 page, no columns/tables, .docx or text PDF).
3. Client-facing texts in Darija; CV and cover letter in French.
4. No generic words ("hardworking", "travailleur acharné"). Use strong, measurable, Canada-specific keywords with numbers.
5. Replace placeholders before sending: `[RIB CIH]`, `[RIB ATTIJARI]`, `[الاسم الكامل] — [رقم الهاتف]` (Cash Plus / WafaCash), `[رقم Orange Money]`, `[LINK HERE]`, `[الاسم]`.

## Personalization (v1.1.0)

Everything is set for:

- Working page name: **Canada CV Maroc** (Facebook Page not created yet)
- Target: **all Morocco**, 18–35
- Facebook Ads budget: **100 DH in month 1**
- Payment: **CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money**
- Proof: **real screenshots only** (CV, WhatsApp thank-you messages, receipts). No fake numbers.

To change anything, edit the `0. PROFILE` block at the top of `content.py`:

```python
BRAND_NAME = "Canada CV Maroc"
WHATSAPP_NUMBER = "+212 7 11996693"  # 9 digits after +212 (complete)
TARGET_AREA = "All Morocco — 18–35, men and women"
ADS_BUDGET = "100 DH in month 1"
PAYMENT_METHODS = {"CIH Bank": ..., "Attijari": ..., "Cash Plus": ..., "WafaCash": ..., "Orange Money": ...}
```

## Current placeholders to personalize

- Real payment details: CIH RIB, Attijari RIB, Cash Plus (name + phone), WafaCash (name + phone), Orange Money number
- Google Form link (`[LINK HERE]`)
- Screenshots of your first deliveries (proof on the page)
