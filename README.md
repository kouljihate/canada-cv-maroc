# Canada CV Maroc — Streamlit Toolkit

Ready-to-use sales kit for selling Canadian CV services in Morocco via Facebook Ads + WhatsApp.

- Client-facing texts (ads, WhatsApp) are in **Moroccan Darija**.
- CV and cover letter are in **Canadian French** (ATS-friendly, no photo, no date of birth, no marital status).
- Never promise a visa, a work contract or a job. Official line: **"We send your CV to 200 companies and increase your chances."**

## What is inside

| Tab | Content |
|---|---|
| Overview | Offer, prices (149 / 349 / 599 DH), target, compliance line |
| 1 · Business plan | 1-page business plan + 30-day launch plan (Facebook + WhatsApp) |
| 2 · CV template + example | Fillable FR CV template, filled example (Construction Electrician, Agadir, OFPPT 2021), 15-line cover letter, ATS rules, CV generator |
| 3 · Facebook ads (5) | Construction, Hospitality, Driving, Nursing, General trades: hook, Darija ad text, CTA, visual idea + 5 headlines |
| 4 · WhatsApp automation | 9 paste-ready Darija messages: welcome, offer, 4 objections, payment, after payment, after delivery |
| 5 · 3 questions | The 3 questions needed to personalize everything |

Every text block has a copy button (top-right of the box) and a download button.

## Run locally

```bash
cd canada-cv-maroc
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
canada-cv-maroc/
├── app.py            # Streamlit UI, navigation, CV generator
├── content.py        # All copy: business plan, CV, letter, ads, WhatsApp scripts
├── VERSION           # App version (shown in the sidebar)
├── CHANGELOG.md      # Version history
├── requirements.txt
├── README.md
└── .gitignore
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
5. Replace placeholders before sending: `[RIB HERE]`, `[LINK HERE]`, `[الاسم]`, `[اسم الصفحة]`, `[عدد]`, `wa.me/[YOUR NUMBER]`.

## Current placeholders to personalize

- Page/shop name and WhatsApp number
- Real RIB / Cash Plus / Orange Money details
- Google Form link
- Real proof: number of clients, video/screenshot testimonials
- Monthly Facebook Ads budget (DH)
