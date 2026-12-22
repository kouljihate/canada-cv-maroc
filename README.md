# CV Services — Canada CV Maroc (Website)

Project folder: `CV Services`. Sales website for selling Canadian CV services in Morocco via Facebook Ads + WhatsApp.

- Client-facing texts are in Arabic (MSA), French and English (5 language modes).
- CV and cover letter are in Canadian French (ATS-friendly, no photo, no date of birth, no marital status).
- Never promise a visa, a work contract or a job. Official line: **"We send your CV to 200 companies and increase your chances."**

## What is inside

One web app only: **`website/`** — public landing page (DaisyUI 5 + Tailwind CSS 4, 5 language modes, local fonts Comfortaa + VIP Rawy) served by `website/server.py` (Python standard library + `pymongo`), plus a private admin area on `/admin` (offers, settings, emails, visitors, activity statistics). See `website/README.md`.

The old Streamlit toolkit (`app.py`, `content.py`) and the customer portal (`portal/`) were removed in v2.0.0. The website is the only app.

## Run with Docker (recommended)

```bash
cd "CV Services/website"
docker compose up -d --build     # build the image and start it
# open http://127.0.0.1:8080  (admin: http://127.0.0.1:8080/admin)
```

- Container name: `canada-cv-maroc-website` · image: `canada-cv-maroc-website:2.0.0`
- Port: `8080` on your computer → `80` in the container.
- Data is kept in the Docker volume `website_data` (`/app/data/site.json`, `stats.json`, `visits.log`).
- The request form saves to the local MongoDB on the host (`127.0.0.1:27017`).

## Run locally without Docker

```bash
cd "CV Services/website"
python -m pip install "pymongo>=4.6,<5"
python server.py
# open http://127.0.0.1:8080
```

Start a MongoDB on `127.0.0.1:27017` for the request form.

## Project structure

```
CV Services/
├── VERSION           # App version (shown in the footer and admin)
├── CHANGELOG.md      # Version history
├── README.md
├── .gitignore
└── website/          # Public landing page + admin area (/admin)
    ├── server.py       # site + admin API + request form API (Python standard library + pymongo)
    ├── index.html
    ├── admin.html      # private admin page (not linked from the home page)
    ├── package.json
    ├── Dockerfile      # python:3.12-slim image
    ├── docker-compose.yml  # docker compose up -d --build -> http://127.0.0.1:8080
    ├── .env.example    # ADMIN_USERNAME, ADMIN_PASSWORD, SMTP_*, MONGO_*
    └── static/
        ├── fonts/    # Comfortaa (EN/FR) + VIP Rawy (AR)
        ├── style/    # input.css (source) + modern.css + output.css (built)
        ├── img/      # logo.svg, favicon.svg, hero.svg
        └── js/       # i18n.js (FR/AR texts) + app.js + admin.js + admin-i18n.js
```

## Versioning and auto-push workflow

- The version is stored in `VERSION` (SemVer: `MAJOR.MINOR.PATCH`).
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

## Content rules (hard rules)

1. Never write "we guarantee visa / work contract / job". Write: "We send your CV to 200 companies and increase your chances."
2. CV: no photo, no date of birth, no marital status; simple ATS format (1 page, no columns/tables, .docx or text PDF).
3. Client-facing texts in Arabic (MSA), French and English; CV and cover letter in French.
4. No generic words ("hardworking", "travailleur acharné"). Use strong, measurable, Canada-specific keywords with numbers.
5. Replace placeholders before sending: `[RIB CIH]`, `[RIB ATTIJARI]`, `[الاسم الكامل] — [رقم الهاتف]` (Cash Plus / WafaCash), `[رقم Orange Money]`, `[LINK HERE]`, `[الاسم]`.

## Personalization

- Working page name: **Canada CV Maroc**
- Target: **all Morocco**, 18–35
- Facebook Ads budget: **100 DH in month 1**
- Payment: **CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money**
- Proof: **real screenshots only** (CV, WhatsApp thank-you messages, receipts). No fake numbers.

## Current placeholders to personalize

- Real payment details: CIH RIB, Attijari RIB, Cash Plus (name + phone), WafaCash (name + phone), Orange Money number
- Google Form link (`[LINK HERE]`)
- Screenshots of your first deliveries (proof on the page)
