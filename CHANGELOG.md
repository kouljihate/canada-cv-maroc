# Changelog

All notable changes to this project are documented here.
Format based on Keep a Changelog. Versioning follows SemVer.

## [2.1.2] — 2026-12-24

### Changed

- Streamlit admin login now repairs stale credentials so admin/admin123 works even when a stored site document holds an old password hash.
- Docker website admin login applies the same repair.

## [2.0.4] — 2026-12-24

### Changed

- Admin page theme switched to the light maple theme (same as home page).
- Website version 2.0.4 in render.yaml, website/package.json, website/docker-compose.yml, website/Dockerfile, website/index.html, website/admin.html and website/README.md.

## [2.1.1] — 2026-12-24

### Added

- Request form: two ways to send a request — a regular CV file and/or the ATS fields (target job, education, experience, skills, languages). At least one option is required.
- The Send request button is disabled until at least one option is selected.
- Server and Streamlit app accept a CV only, ATS fields only, or both; the admin Requests view shows the ATS fields.
- French and Arabic texts for the new form labels and messages.

### Changed

- Version 2.1.1 in `VERSION`, `app.py` and `.streamlit/secrets.toml.example`.
- Website version 2.0.3 in `render.yaml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `website/index.html`, `website/admin.html` (`?v=2.0.3`, footer badge `v2.0.3`) and `website/README.md`.

## [2.1.0] — 2026-12-22

### Added

- Root Streamlit app `app.py` (home page, packs, request form, admin area, settings, offers, emails, requests, dashboard stats) using MongoDB Atlas.
- `.streamlit/secrets.toml.example` for Streamlit Cloud secrets.
- `requirements.txt` for Streamlit Cloud.
- Version 2.1.0.

## [2.0.2] — 2026-12-22

### Changed

- Docker image now installs `dnspython` so `mongodb+srv://` Atlas URLs work.
- `.env.example` documents `MONGO_URL`, `MONGO_DB`, `MONGO_COLLECTION` with an Atlas example (URL-encode special password characters).
- Local container now uses the user's MongoDB Atlas cluster for the request form (`.env`, gitignored).
- Version 2.0.2 in `VERSION`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html` / `admin.html` (`?v=2.0.2`, footer badge `v2.0.2`) and `website/README.md`.

## [2.0.1] — 2026-12-22

### Added

- `render.yaml` Render Blueprint to deploy the website Docker image from this repo (web service, health check, persistent disk `website-data`, env vars including `MONGO_URL`).
- `website/README.md`: Render deploy steps and free MongoDB Atlas setup steps.
- Version 2.0.1 in `VERSION`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html` / `admin.html` (`?v=2.0.1`, footer badge `v2.0.1`) and `website/README.md`.

## [2.0.0] — 2026-12-22

### Removed

- Root Streamlit toolkit: `app.py`, `content.py`, `requirements.txt` and `.devcontainer/`. The website is now the only web app in the repo.
- Customer portal: the whole `portal/` directory (Streamlit app, config, database, doc generator, Docker files, static assets).

### Changed

- `README.md` rewritten for the single website app (Docker on port 8080, local run, project structure, content rules). Removed all Streamlit and portal instructions.
- `.gitignore` no longer references the portal data folder.
- Version bumped to 2.0.0 in `VERSION`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html` / `admin.html` (`?v=2.0.0`, footer badge `v2.0.0`) and `website/README.md`. Website image `canada-cv-maroc-website:2.0.0` rebuilt and running on port 8080.

## [1.20.0] — 2026-12-22

### Added

- `/admin` Admin tab: new **Activity statistics** card with graphics (no external library): summary cards (visits all time, unique visitors, visits today, admin visits, requests received, emails sent, contacts, offers), a grouped bar chart of the last 14 days (visits, requests, emails sent), horizontal bars for visits by language and traffic sources, and a Reload button. Three languages (EN, FR, AR) via `a.stats.*` keys.
- New private endpoint `GET /admin/api/stats` in `server.py` (`activity_stats`): reads `data/stats.json`, `data/visits.log`, the MongoDB `requests` collection and the email log. It still answers when MongoDB is down and shows a warning.
- Version 1.20.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.20.0`, footer badge `v1.20.0`) and READMEs. Website image `canada-cv-maroc-website:1.20.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.20.0` built but not started.

## [1.19.0] — 2026-12-22

### Added

- Home page menu: new **Request** link (`#request`) at the start of the top menu, before **Packs**, to jump to the request form. Texts: EN `Request`, FR `Demande` (`nav.request` in `i18n.js`), AR `الطلب`.
- Version 1.19.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.19.0`, footer badge `v1.19.0`) and READMEs. Website image `canada-cv-maroc-website:1.19.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.19.0` built but not started.

## [1.18.0] — 2026-12-22

### Changed

- `/admin`: the tab row (Offers, Settings, Emails, Visitors, Admin) is centered in its row with `justify-content: center` on `.adm-tabs` (same look, same fonts).
- Version 1.18.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.18.0`, footer badge `v1.18.0`) and READMEs. Website image `canada-cv-maroc-website:1.18.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.18.0` built but not started.

## [1.17.0] — 2026-12-22

### Added

- Home page: new **request form** section before **Packs** (`#request`): Full name, Email, Phone (WhatsApp), Upload CV (PDF, DOC or DOCX, max 4 MB). Texts in the 5 language modes (`req.*` keys in `i18n.js`; `data-i18n-placeholder` support added to `app.js`). Client checks + server checks.
- `POST /api/requests` in `server.py`: checks the fields, reads the CV (base64), and saves one document in MongoDB: `createdAt`, `name`, `email`, `phone`, `cv` (filename, contentType, size, sha256, data), `ip`, `language`, `userAgent`. Returns 201 with the id, 400 for bad input, 503 when MongoDB is down.
- Saved in the local MongoDB already running on the host (`127.0.0.1:27017`). `website/docker-compose.yml`: env `MONGO_URL` (default `mongodb://host.docker.internal:27017`), `MONGO_DB` (`canada_cv_maroc`), `MONGO_COLLECTION` (`requests`), and `extra_hosts: host.docker.internal:host-gateway`. No new database container was added.
- `Dockerfile` installs `pymongo` (with `--no-cache-dir`).
- New styles in `modern.css` for the form (`.req-*`); `output.css` rebuilt.
- Version 1.17.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.17.0`, footer badge `v1.17.0`) and READMEs. Website image `canada-cv-maroc-website:1.17.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.17.0` built but not started.

## [1.16.0] — 2026-12-22

### Changed

- `/admin` has its own theme: dark "midnight teal" (deep blue night background, dark cards, teal buttons and tabs, amber touch). The fonts, sizes, spacing and layout stay the same as before and as the home page.
- Admin toast colors in `admin.js` match the new theme (dark teal for OK, dark red for error).
- Version 1.16.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.16.0`, footer badge `v1.16.0`) and READMEs. Website image `canada-cv-maroc-website:1.16.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.16.0` built but not started.

## [1.15.0] — 2026-12-22

### Changed

- Home page: the visits badge is now a plain badge (not a button, not clickable). The popup, its CSS and its texts were removed. The badge shows only the total views from `/api/site`.
- `/admin`: the visit log list has its own **Visitors** tab (Visiteurs / الزوار), with the limit selector (25 / 100 / 500 / 1000), **Reload log** and the table (date UTC, kind, IP, page, referrer, browser, language). The Admin tab now holds only the password form and System info.
- Version 1.15.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.15.0`, footer badge `v1.15.0`) and READMEs. Website image `canada-cv-maroc-website:1.15.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.15.0` built but not started.

## [1.14.0] — 2026-12-22

### Added

- Admin top bar: new **Home page** button (next to **Log out**) that opens the public home page (`/`). Translated: Page d'accueil / الصفحة الرئيسية.

### Changed

- Version 1.14.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.14.0`, footer badge `v1.14.0`) and READMEs. Website image `canada-cv-maroc-website:1.14.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.14.0` built but not started.

## [1.13.0] — 2026-12-22

### Added

- Admin page (`/admin`) now has the same 5 language modes as the home page: Arabic, French, English, Arabic + English, Arabic + French. Selector in the top bar; the choice is saved in the browser (`ccm-admin-lang`).
- All admin texts translated: login, tabs (Offers, Settings, Emails, Admin), offers editor, settings fields, email templates/contacts/send, password, visit log and system info. English in `admin.html`/`admin.js`, French and Arabic in new `website/static/js/admin-i18n.js`.
- Arabic mode is right to left; fonts stay Comfortaa (Latin and numbers) + VIP Rawy (Arabic).
- Duo modes show both lines on static labels (`.is-duo`); generated content (tables, offer cards) uses Arabic + the second language's first part as before.

### Changed

- Version 1.13.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.13.0`, footer badge `v1.13.0`) and READMEs. Website image `canada-cv-maroc-website:1.13.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.13.0` built but not started.

## [1.12.0] — 2026-12-22

### Changed

- Visit log list is now for the admin only. `/api/site` sends the counters only (no IP, no log rows); the public popup from the footer badge shows the counters and a note that the log is private.
- New private endpoint `/admin/api/visits?limit=N` (1 to 1000, admin session required): counters, last N log lines and total logged lines.
- `/admin` → **Admin** tab → **Visit log**: limit selector (25 / 100 / 500 / 1000), **Reload log** button, columns date (UTC), kind, IP, page, referrer, browser, language.
- Version 1.12.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.12.0`, footer badge `v1.12.0`) and READMEs. Website image `canada-cv-maroc-website:1.12.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.12.0` built but not started.

## [1.11.0] — 2026-12-22

### Changed

- Footer right side: the visit counter is now a badge (`Visits: N`) next to the version badge, in place of the plain line under the tagline.
- Click on the badge → popup with the visit details: total views, unique visitors, today (UTC), and the last 25 visits (date UTC, IP, page, referrer, browser, language). Close with ×, click outside, or Esc. Texts in English, French and Arabic.
- `/api/site` now returns `visits: { summary, recent }` so the popup works without login.
- Version 1.11.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.11.0`, footer badge `v1.11.0`) and READMEs. Website image `canada-cv-maroc-website:1.11.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.11.0` built but not started.

## [1.10.0] — 2026-12-22

### Added

- Visitor counter on the website: the footer shows `Visits: N` (translated: Visites / الزيارات). The number comes from `/api/site` (`visits` object).
- Visit log file `data/visits.log` in the website Docker volume (`/app/data/visits.log`). One JSON line per visit: `at` (UTC datetime), `kind` (`page` or `admin`), `ip`, `path`, `query`, `referrer`, `userAgent`, `language`.
- Visit counters in `data/stats.json`: total views, unique visitors and views today (UTC). Unique visitors are counted by a random browser cookie (`ccm_vid`, 1 year); if the browser sends no cookie, a hash of the IP is used. Only home page views are counted; `/admin` opens go to the log without changing the counter.
- Admin area: new **Visitors** card in the Admin tab (summary + last 25 visits: date, IP, page, referrer, browser) and three new rows in System info.

### Changed

- Version 1.10.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `website/Dockerfile`, `index.html`/`admin.html` (`?v=1.10.0`, footer badge `v1.10.0`) and READMEs. Website image `canada-cv-maroc-website:1.10.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.10.0` built but not started.

## [1.9.0] — 2026-12-22

### Added

- Private admin area on `http://127.0.0.1:8080/admin` (not linked from the home page, `noindex`). Sign in with username and password (default `admin` / `admin123`, set with `ADMIN_USERNAME` / `ADMIN_PASSWORD`). Tabs:
  - **Offers:** edit the 3 packs — name, price, currency, ribbon, featured card, button text, features list. Values saved here replace the pack texts on the home page in all languages.
  - **Settings:** brand name, WhatsApp digits and shown number, pre-filled message, top badge, payment note, footer copyright line, website address.
  - **Emails:** email templates (name, subject, body), contacts list, send with SMTP and last-send log. Sending needs `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM` in `website/docker-compose.yml` or `.env`; without them the tab shows "SMTP is not configured".
  - **Admin:** change password, system info (version, counts, SMTP status).
- `website/server.py`: small server built on the Python standard library (no pip package). Serves `index.html`, `/static/*`, `admin.html`, and the JSON API: public `/api/site` (settings + offers) and private `/admin/api/*` (login, logout, settings, offers, emails, send, password). Passwords are stored as PBKDF2 hashes; sessions use an HMAC-signed HttpOnly cookie (12 h).
- `website/admin.html` and `website/static/js/admin.js`: admin page and its logic (English UI).
- Website Docker image is now `python:3.12-slim` with `website_data` volume (`/app/data/site.json`) instead of nginx. `website/nginx.conf` removed. New `website/.env.example`.
- `app.js` reads `/api/site` on load and applies the admin values to the home page (contact links, badge, payment note, footer line, packs). Without the API (plain static hosting) the page stays as it is.

### Changed

- Version 1.9.0 in `VERSION`, `content.py`, `portal/config.py`, `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `index.html` (`?v=1.9.0`, footer badge `v1.9.0`) and READMEs. Website image `canada-cv-maroc-website:1.9.0` rebuilt and running on port 8080; portal image `canada-cv-maroc-portal:1.9.0` built but not started.

## [1.8.4] — 2026-12-22

### Changed

- One version number for the whole project: `VERSION`, `content.py`, `portal/config.py` (`PORTAL_VERSION`), `portal/docker-compose.yml`, `website/package.json`, `website/docker-compose.yml`, `index.html` (`?v=` and footer badge) and both READMEs now show 1.8.4.
- Website image `canada-cv-maroc-website:1.8.4` rebuilt and running on port 8080. Portal image `canada-cv-maroc-portal:1.8.4` built but not started (no portal container).

## [1.8.3] — 2026-12-22

### Changed

- Docker: the portal container `canada-cv-maroc-portal` (port 8081) is removed. Only the website stays up on port 8080. Portal code, image `1.8.1` and data volume `portal_portal_data` are kept.
- WhatsApp number completed to `+212 7 11996693` (`212711996693`) in the website (`index.html`, `app.js`), `content.py`, `portal/config.py` and both READMEs. All WhatsApp links on the website use the new number.
- Footer version badge now shows `v1.8.3`; `index.html` loads `output.css`, `i18n.js` and `app.js` with `?v=1.8.3`.
- `VERSION`, `content.py`, `website/package.json` and `website/docker-compose.yml` set to 1.8.3; website image rebuilt.

## [1.8.2] — 2026-12-22

### Changed

- Website footer, right side: now shows only `© 2026 Canada CV Maroc` plus a version badge (`v1.8.2`). The disclaimer and currency lines were removed from the footer; they stay in the hero note and the FAQ.
- New `.version-badge` style in `website/static/style/modern.css` (built into `output.css`).
- `index.html` loads `output.css`, `i18n.js` and `app.js` with `?v=1.8.2`.
- `VERSION`, `content.py`, `website/package.json` and `website/docker-compose.yml` set to 1.8.2; website image rebuilt.

## [1.8.1] — 2026-12-21

### Changed

- DaisyUI theme fixed: `input.css` now enables the custom `maple` theme (`themes: "maple" --default;`) instead of `light`, so DaisyUI components use the maple red, cream and gold colors.
- CSS rebuilt and both Docker images rebuilt and relaunched.

## [1.8.0] — 2026-12-21

### Changed

- Docker images rebuilt and containers relaunched: website `canada-cv-maroc-website:1.8.0` (port 8080) and portal `canada-cv-maroc-portal:1.8.0` (port 8081).
- One version number for the whole project: `VERSION`, `content.py`, `portal/config.py`, `website/package.json` and both `docker-compose.yml` files set to 1.8.0.
- `index.html` loads `output.css`, `i18n.js` and `app.js` with `?v=1.8.0` to avoid old cached files.

## [1.7.0] — 2026-12-21

### Changed

- Website (`website/`) redesigned with a modern look: warm cream background with red and gold glows, fine grid and maple watermark; glass cards with soft shadows; gradient red buttons with a shine on hover; gold call-to-action button; gradient headings and section underline bars; dark footer with a red-gold line.
- New stylesheet `website/static/style/modern.css` imported by `input.css` and built into `output.css`.
- Fonts kept everywhere: Comfortaa for Latin text and numbers, VIP Rawy for Arabic text. In Arabic mode, numbers still show in Comfortaa.
- `index.html` loads `output.css` and the JS files with `?v=1.7.0` to avoid old cached styles.
- Website image tag bumped to `canada-cv-maroc-website:1.7.0`; `VERSION` and `content.py` bumped to 1.7.0.

## [1.6.0] — 2026-12-21

### Changed

- Portal Arabic mode: numbers and Latin characters now show in Comfortaa, while Arabic text stays in VIP Rawy. The Arabic font faces use `unicode-range` for Arabic blocks only, so digits fall back to Comfortaa.
- Portal image tag bumped to `canada-cv-maroc-portal:1.6.0`.

## [1.5.0] — 2026-12-21

### Added

- Customer portal in `portal/` (Streamlit) with two phases:
  - Public phase (no credentials): packs, order form, order reference, payment methods and WhatsApp proof button.
  - Client phase (credentials): follow-up only — order status and history, document downloads (when the admin publishes them), messages, password change.
- Admin back office: orders list and status updates, payment record, client credentials (auto username + password, password reset with WhatsApp message), CV ATS / cover letter / recommendation letter editor with `.docx` export and publish toggle, message replies, admin password change.
- Database object `db` (class `Database`, SQLite) in `portal/db.py`: orders, customers, documents, messages, status history. Local file `portal/data/cv_services.db`; Docker volume `portal_data`.
- `portal/docgen.py`: French ATS CV, cover letter, recommendation letter → `.docx` (python-docx, Calibri, one column, no photo) + text preview.
- Same identity as the website: maple colors, Comfortaa + VIP Rawy local fonts, logo. Client area in French, Arabic (MSA), English.
- Docker: `portal/Dockerfile` (python:3.12-slim, health check), `portal/docker-compose.yml` (port 8081 → 8501, volume, admin env vars), `portal/.env.example`.
- README section for the portal.

## [1.4.0] — 2026-12-21

### Changed

- Project moved to its own folder: `D:\Projects\FreeBuff\CV Services` (Streamlit toolkit at the root, website in `website/`). The old `Etsy/canada-cv-maroc` folder is removed.
- README run commands updated to the new folder path.
- Docker image tag bumped to `canada-cv-maroc-website:1.4.0`; the container is rebuilt from the new location.
- Git remote unchanged: `https://github.com/kouljihate/canada-cv-maroc` (history kept).

## [1.3.0] — 2026-12-21

### Added

- Docker setup for the website: `website/Dockerfile` (nginx 1.27 alpine, static files only, health check), `website/nginx.conf` (gzip, cache headers, security headers, UTF-8), `website/docker-compose.yml` (port 8080 → 80, restart unless-stopped), `website/.dockerignore`.
- `website/README.md`: Docker run, stop, logs and rebuild steps.

## [1.2.0] — 2026-12-21

### Added

- Modern static website in `website/` with DaisyUI 5 + Tailwind CSS 4 (custom theme « maple »), built locally, no external requests.
- 5 language modes in the top bar: Arabic, French, English, Arabic + English (duo), Arabic + French (duo). Saved in the browser; share link with `?lang=ar-fr`.
- Local fonts: Comfortaa for English/French, VIP Rawy for Arabic.
- Organized assets: `static/fonts`, `static/style` (`input.css` source + built `output.css`), `static/img` (logo, favicon, hero), `static/js` (`i18n.js`, `app.js`).
- Landing page sections: hero, 3 packs (149 / 349 / 599 DH), how it works, trades, 5 ATS rules, screenshot proof, sample CV, FAQ, WhatsApp CTA, footer.
- `website/README.md`: languages, folder tree, build, publish, edit texts, font licenses.

## [1.1.0] — 2026-12-21

### Added

- Profile block at the top of `content.py`: `BRAND_NAME`, `WHATSAPP_NUMBER`, `WHATSAPP_LINK`, `TARGET_AREA`, `ADS_BUDGET`, `PAYMENT_METHODS`. Edit one line and the whole app changes.
- New tab `5 · My answers`: your 3 answers plus the list of what is still needed.
- New business plan section 5: proof plan with real screenshots (CV, WhatsApp thank-you messages, receipts).
- Payment message now shows 5 methods: CIH Bank, Attijari, Cash Plus, WafaCash, Orange Money.
- Sidebar shows the WhatsApp number, the link, the target and the ads budget.
- Warning shown when the WhatsApp number is incomplete.

### Changed

- Working page name set to « Canada CV Maroc » (no page created yet).
- Target changed from 6 cities to all Morocco.
- Ads budget changed from 1 500–3 000 DH to 100 DH in month 1; unit economics and the 30-day plan recalculated (1 Gold sale covers the ads budget).
- Scam objection rewritten: no fake client numbers. Show a free CV sample, receipts, screenshot of the work.
- After-delivery message asks for a video or a screenshot.
- Ads CTA now uses the real WhatsApp link.

## [1.0.0] — 2026-12-21

### Added

- Initial Streamlit app with 6 sections: Overview, Business plan, CV template + example, 5 Facebook ads (Darija), WhatsApp Business automation (Darija), 3 personalization questions.
- 1-page business plan with 30-day launch plan and unit economics.
- French ATS CV template, filled example (Construction Electrician, Agadir, OFPPT 2021), 15-line cover letter, ATS rules.
- Fillable CV generator in French with download.
- 5 Facebook ads (Construction, Hospitality, Driving, Nursing, General trades) with hooks, Darija texts, CTAs, visual ideas, and 5 headlines.
- 9 WhatsApp Business scripts in Darija: welcome, offer (Gold pushed), 4 objections, payment, after payment, after delivery.
- Copy-ready blocks with download buttons.
- README with run, deploy, versioning and auto-push workflow.
- `VERSION`, `CHANGELOG.md`, `requirements.txt`, `.gitignore`.
