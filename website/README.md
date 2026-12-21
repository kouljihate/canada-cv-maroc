# Canada CV Maroc — Website (DaisyUI 5 + Tailwind CSS 4)

Modern landing page for the Canada CV service. Static files, no backend, no external requests.
Fonts, CSS, images and scripts are all local.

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
├── index.html                  # Page markup (English base text + data-i18n keys)
├── package.json                # Build scripts (Tailwind CLI + daisyUI)
├── package-lock.json
├── README.md
└── static/
    ├── fonts/                  # Local fonts (no Google Fonts request)
    │   ├── comfortaa-latin-{400,500,600,700}-normal.woff2
    │   ├── comfortaa-latin-ext-{400,600,700}-normal.woff2
    │   ├── VIPRawy-Regular.ttf
    │   └── VIPRawy-Bold.otf
    ├── style/
    │   ├── input.css           # Source: Tailwind, daisyUI theme "maple", fonts, RTL rules
    │   └── output.css          # Built file (minified) — this is what the page loads
    ├── img/
    │   ├── logo.svg
    │   ├── favicon.svg
    │   └── hero.svg
    └── js/
        ├── i18n.js             # French + Arabic translations
        └── app.js              # Language switcher, duo mode, WhatsApp links
```

## Run locally

```bash
cd canada-cv-maroc/website
python -m http.server 8080
# open http://127.0.0.1:8080
```

## Change the CSS (after editing `input.css` or Tailwind classes)

```bash
cd canada-cv-maroc/website
npm install          # once
npm run build:css    # writes static/style/output.css
```

`npm run watch:css` rebuilds on every save.

## Publish

The site is 100% static. Upload the `website/` folder to any static host:
GitHub Pages, Netlify, Cloudflare Pages, Vercel. The entry point is `index.html`.
No build step is needed on the host because `output.css` is already built.

## Edit the contact

In `static/js/app.js`, top of the file:

```js
var CONFIG = {
  whatsapp: "2127996693",          // digits only, with country code
  whatsappDisplay: "+212 7 996693",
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
