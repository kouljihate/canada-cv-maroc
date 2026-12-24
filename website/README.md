# Canada CV Maroc — Website (DaisyUI 5 + Tailwind CSS 4)

Modern landing page for the Canada CV service, served by a small Python server (`server.py`, standard library only, no external requests).
Fonts, CSS, images and scripts are all local. A private admin area is available on `/admin` (not linked from the home page).

## Languages (5 choices in the top bar)

| # | Mode | Code | Direction | Font |
|---|---|---|---|---|
| 1 | Arabic | `ar` | RTL | VIP Rawy |
| 2 | French | `fr` | LTR | Comfortaa |
| 3 | English | `en` | LTR | Comfortaa |
| 4 | Arabic + English (duo) | `ar-en` | Arabic part RTL, English part LTR | VIP Rawy + Comfortaa |
| 5 | Arabic + French (duo) | `ar-fr` | Arabic part RTL, French part LTR | VIP Rawy + Comfortaa |

- The choice is saved in the browser (`localStorage`).
- Share a language directly with the URL: `index.html?lang=ar-fr`.
- In duo modes, each text block shows two lines: Arabic first, then English or French.
- English text lives in `index.html`. French and Arabic live in `static/js/i18n.js`.

## Folder structure

```
website/
├── server.py                   # Site server + admin API + request form API (pymongo for MongoDB)
├── index.html                  # Page markup (English base text + data-i18n keys)
├── admin.html                  # Private admin page (served at /admin)
├── package.json                # Build scripts (Tailwind CLI + daisyUI)
├── package-lock.json
├── Dockerfile                  # python:3.12-slim image
├── docker-compose.yml          # One service on port 8080 + website_data volume (uses local MongoDB on the host)
├── .env.example                # ADMIN_USERNAME, ADMIN_PASSWORD, SMTP_*
├── .dockerignore
├── README.md
└── static/
    ├── fonts/                  # Local fonts (no Google Fonts request)
    │   ├── comfortaa-latin-{400,500,600,700}-normal.woff2
    │   ├── comfortaa-latin-ext-{400,600,700}-normal.woff2
    │   ├── VIPRawy-Regular.ttf
    │   └── VIPRawy-Bold.otf
    ├── style/
    │   ├── input.css           # Source: Tailwind, daisyUI theme "maple", fonts, RTL rules
    │   ├── modern.css          # Modern look: background glows, glass cards, gradient buttons
    │   └── output.css          # Built file (minified) — this is what the page loads
    ├── img/
    │   ├── logo.svg
    │   ├── favicon.svg
    │   └── hero.svg
    └── js/
        ├── i18n.js             # French + Arabic translations
        ├── app.js              # Language switcher, duo mode, WhatsApp links, applies /api/site
        └── admin.js            # Admin page logic (offers, settings, emails, password)
```

## Run locally

```bash
cd "CV Services/website"
python server.py
# open http://127.0.0.1:8080  (admin: http://127.0.0.1:8080/admin)
```

The data file is `website/data/site.json` (created on first start, not in Git).

## Run with Docker

```bash
cd "CV Services/website"
docker compose up -d --build     # build the image and start it
# open http://127.0.0.1:8080
```

| Command | What it does |
|---|---|
| `docker compose up -d --build` | Build the image and start the container in the background |
| `docker compose ps` | Show the container state and the port |
| `docker compose logs -f` | Show the server logs |
| `docker compose down` | Stop and remove the container |
| `docker compose restart` | Restart after a rebuild |

- Container name: `canada-cv-maroc-website` · image: `canada-cv-maroc-website:2.0.4`
- Port: `8080` on your computer → `80` in the container.
- The image is `python:3.12-slim` and runs `python server.py`. It serves the home page, `/static/`, `/admin` and the JSON API. Data is kept in the Docker volume `website_data` (`/app/data/site.json`), so it survives rebuilds.
- A health check calls `/health` every 30 s.
- After you change `index.html`, `static/` or `output.css`, run `docker compose up -d --build` again.
- If port 8080 is busy on your computer, change `"8080:80"` in `docker-compose.yml`.

## Change the CSS (after editing `input.css` or Tailwind classes)

```bash
cd "CV Services/website"
npm install          # once
npm run build:css    # writes static/style/output.css
```

`npm run watch:css` rebuilds on every save.

## Request form (home page)

- A form sits on the home page, just before **Packs** (`#request`). Fields: Full name, Email, Phone (WhatsApp), CV file (PDF, DOC or DOCX, max 4 MB).
- Texts exist in the 5 language modes (English in `index.html`, French and Arabic in `static/js/i18n.js` with keys `req.*`).
- The form posts JSON to `POST /api/requests` (`name`, `email`, `phone`, `cvName`, `cvType`, `cvData` as base64, `language`). The server checks the fields and saves one document in the local MongoDB collection `requests` (database `canada_cv_maroc`): `createdAt`, `name`, `email`, `phone`, `cv` (`filename`, `contentType`, `size`, `sha256`, `data`), `ip`, `language`, `userAgent`. The CV file is stored inside the document (max 4 MB).
- The data goes to the local MongoDB (`mongod`) that runs on the host at `127.0.0.1:27017`. The website container connects to `host.docker.internal:27017` (env `MONGO_URL`, default `mongodb://host.docker.internal:27017`; `MONGO_DB` default `canada_cv_maroc`; `MONGO_COLLECTION` default `requests`). Set `MONGO_URL` in `.env` to use another MongoDB.
- If MongoDB is down, the form shows an error and asks to try again. Check documents with: `docker exec -it canada-cv-maroc-website python -c "import os,pymongo; c=pymongo.MongoClient(os.environ['MONGO_URL']); print(list(c[os.environ['MONGO_DB']][os.environ['MONGO_COLLECTION']].find({}, {'cv': 0}).sort('_id', -1).limit(10)))"`.
- Local run without Docker: start a MongoDB on `127.0.0.1:27017` and run `pip install pymongo`.

## Admin area (`/admin`)

Open `http://127.0.0.1:8080/admin` directly. No link points to it from the home page, and the page asks search engines not to index it.

A **Home page** button in the top bar (next to **Log out**) goes back to the public site (`/`).

The admin page has the same 5 language modes as the home page (selector in the top bar): Arabic, French, English, Arabic + English, Arabic + French. The choice is saved in the browser (`ccm-admin-lang`). Texts are in `admin.html` (English), `static/js/admin-i18n.js` (French and Arabic). In Arabic mode the page is right to left, and numbers stay in Comfortaa while Arabic uses VIP Rawy.

- Sign in with `ADMIN_USERNAME` / `ADMIN_PASSWORD` (defaults `admin` / `admin123`). Change the password in the **Admin** tab. The password is saved as a PBKDF2 hash in the data file; the env values are used only on the first start.
- **Offers:** name, price, currency, ribbon, featured card, button text and feature list of the 3 packs. Saved values replace the pack texts on the home page in all languages.
- **Settings:** brand name, WhatsApp digits and shown number, pre-filled message, top badge, payment note, footer copyright line, website address.
- **Emails:** templates (name, subject, body), contacts, send now, last-send log. Sending uses SMTP: set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM` in `.env` or `docker-compose.yml` and restart. Without SMTP, templates and contacts still work.
- **Admin:** change password, system info.
- The home page reads the saved values from `/api/site` at load and applies them. Sessions use a signed HttpOnly cookie and last 12 hours.

## Visitors and visit log

- The footer shows a `Visits: N` badge (Visites / الزيارات) on the right side, next to the version badge. The number is the total of home page views, read from `/api/site`.
- The badge is not clickable on the home page. It only shows the total views.
- The visit log list (date UTC, kind, IP, page, referrer, browser, language) is for the admin only: `/admin` → **Visitors** tab. Choose last 25 / 100 / 500 / 1000 lines and press **Reload log**. The endpoint `/admin/api/visits?limit=N` needs the admin session; `/api/site` only sends the three counters.
- Every visit writes one JSON line to `data/visits.log` (Docker volume `website_data`, path `/app/data/visits.log`): datetime (UTC), `kind` (`page` for the home page, `admin` for `/admin`), IP, path, query, referrer, browser (`userAgent`) and language (`Accept-Language`).
- Counters in `data/stats.json`: total views, unique visitors and views today (UTC). Unique visitors are counted with a random browser cookie (`ccm_vid`, 1 year). Only home page views are counted.
- The **Admin** tab of `/admin` shows the summary and the last 25 log lines.
- The IP comes from `X-Forwarded-For` when a proxy sends it; otherwise it is the connection address. With Docker on Windows, the connection address is often the Docker gateway (for example `172.31.0.1`), not the real visitor IP. Put a reverse proxy in front that sends `X-Forwarded-For` if you need real IPs; the visitor counter still works with the cookie.

## Publish

For a plain static host (GitHub Pages, Netlify, Cloudflare Pages, Vercel), upload `index.html` and `static/` (no build step: `output.css` is already built). The home page shows the built-in texts then. The admin area (`/admin`) and saved offers/settings need the Docker image or `python server.py`.

## Edit the contact

Easiest way: `/admin` → **Settings** → WhatsApp fields (saved in the data file and applied to the home page).
To change the built-in default, edit `static/js/app.js`, top of the file:

```js
var CONFIG = {
  whatsapp: "212711996693",         // digits only, with country code
  whatsappDisplay: "+212 7 11996693",
  prefilled: "Canada",
};
```

## Edit texts

- English: change the text inside the tags in `index.html` (keep the `data-i18n` key).
- French / Arabic: change the same key in `static/js/i18n.js`.

## Fonts and licenses

- **Comfortaa** — Google Fonts, SIL Open Font License 1.1. Files from the `@fontsource/comfortaa` package.
- **VIP Rawy** — Arabic font. Files taken from public font archives (alfont.com / arfonts). The font info marks it as personal use; for commercial use, check the license with the owner (Ghanem, ar.photoshop.3abber.com) or replace it with a licensed copy. Keep the same family name `VIP Rawy` in `input.css`.

## Compliance rules kept on the page

- Never "visa guaranteed", "work contract guaranteed", "job guaranteed".
- Always "We send your CV to 200 companies and increase your chances."
- No fake numbers, no fake testimonials: proof = real screenshots.

## Deploy on Render (public URL)

1. Create a free MongoDB Atlas cluster (see below) and copy its connection string.
2. Push this repo to GitHub (already at `https://github.com/kouljihate/canada-cv-maroc`).
3. In Render: **New → Blueprint**, pick the repo. Render reads `render.yaml` and creates the web service.
4. In the Render dashboard, set the secret env vars:
   - `ADMIN_PASSWORD` (change from the default)
   - `MONGO_URL` (your Atlas connection string)
   - Optional: `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM` for the Emails tab.
5. Click **Apply**. The site opens at `https://<service-name>.onrender.com` (admin at `/admin`).

The disk `website-data` keeps `site.json`, `stats.json` and `visits.log` across deploys.

### MongoDB Atlas (free cluster)

1. Create a free account at https://www.mongodb.com/atlas.
2. Create a free M0 cluster.
3. Database Access → add a user (username + password).
4. Network Access → allow `0.0.0.0/0` (Render IPs change).
5. Connect → Drivers → copy the connection string and replace `<password>` with your user password. Set it as `MONGO_URL` in Render.
6. Database name stays `canada_cv_maroc` (env `MONGO_DB`).
