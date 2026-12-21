# CV Services — Canada CV Maroc (Streamlit Toolkit + Website)

Project folder: `CV Services`. Ready-to-use sales kit for selling Canadian CV services in Morocco via Facebook Ads + WhatsApp.

- Client-facing texts (ads, WhatsApp) are in **Moroccan Darija**.
- CV and cover letter are in **Canadian French** (ATS-friendly, no photo, no date of birth, no marital status).
- Never promise a visa, a work contract or a job. Official line: **"We send your CV to 200 companies and increase your chances."**

## What is inside

Two parts:

- **`website/`** — public landing page (DaisyUI 5 + Tailwind CSS 4, 5 language modes, local fonts Comfortaa + VIP Rawy). See `website/README.md`.
- **Root Streamlit app** — internal toolkit with business plan, CV, ads and WhatsApp scripts.

| Tab | Content |
|---|---|
| Overview | Offer, prices (149 / 349 / 599 DH), target, compliance line |
| 1 · Business plan | 1-page business plan + 30-day launch plan (Facebook + WhatsApp) |
| 2 · CV template + example | Fillable FR CV template, filled example (Construction Electrician, Agadir, OFPPT 2021), 15-line cover letter, ATS rules, CV generator |
| 3 · Facebook ads (5) | Construction, Hospitality, Driving, Nursing, General trades: hook, Darija ad text, CTA, visual idea + 5 headlines |
| 4 · WhatsApp automation | 9 paste-ready Darija messages: welcome, offer, 4 objections, payment, after payment, after delivery |
| 5 · My answers | Your 3 answers (page name, all Morocco, 100 DH budget, payment methods, screenshot proof) + what is still needed |

Every text block has a copy button (top-right of the box) and a download button.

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
└── website/          # Public landing page (DaisyUI, 5 language modes)
    ├── index.html
    ├── package.json
    ├── Dockerfile      # nginx static image
    ├── docker-compose.yml  # docker compose up -d --build -> http://127.0.0.1:8080
    └── static/
        ├── fonts/    # Comfortaa (EN/FR) + VIP Rawy (AR)
        ├── style/    # input.css (source) + output.css (built)
        ├── img/      # logo.svg, favicon.svg, hero.svg
        └── js/       # i18n.js (FR/AR texts) + app.js (language switcher)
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
WHATSAPP_NUMBER = "+212 7 996693"   # needs 9 digits after +212
TARGET_AREA = "All Morocco — 18–35, men and women"
ADS_BUDGET = "100 DH in month 1"
PAYMENT_METHODS = {"CIH Bank": ..., "Attijari": ..., "Cash Plus": ..., "WafaCash": ..., "Orange Money": ...}
```

## Current placeholders to personalize

- WhatsApp number: `+212 7 996693` has 7 digits after +212. A Moroccan mobile number has 9. Add the 2 missing digits.
- Real payment details: CIH RIB, Attijari RIB, Cash Plus (name + phone), WafaCash (name + phone), Orange Money number
- Google Form link (`[LINK HERE]`)
- Screenshots of your first deliveries (proof on the page)
