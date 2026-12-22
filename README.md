# Canada CV Maroc

Streamlit web app for the Canada CV Maroc service.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set MongoDB and admin credentials in `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example`) or environment variables.

## Deploy on Streamlit Cloud

1. Push this repo to GitHub.
2. In Streamlit Cloud, create a new app with main file `app.py`.
3. In **Settings → Secrets**, paste the contents of `.streamlit/secrets.toml.example` with your real values (MONGO_URL, ADMIN_PASSWORD, etc.).
4. Deploy. The app URL will be shown by Streamlit Cloud.

## Notes

- Request forms are saved in MongoDB Atlas.
- Admin area: `/` → sidebar → Admin. Default login from secrets (`admin` / your password).
- Fonts are embedded from `website/static/fonts` (no CDN).