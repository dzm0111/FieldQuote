# FieldQuote
A local Flask application for small landscaping businesses that need consistent estimates, a quote register, and job-day weather checks. Example rates are illustrative, not researched market prices.

## Run locally (Windows or macOS)
Open this folder in VS Code and open its terminal. Run:

```sh
python -m pip install -r requirements.txt
python setup_env.py
python app.py
```
On macOS, use `python3` if `python` is unavailable. Open http://127.0.0.1:5050. Stop with Ctrl+C. If your port is busy, change PORT in your local .env.

## Configuration
`SECRET_KEY` signs Flask sessions and protects the CSRF token. `PORT` defaults to 5050. `setup_env.py` creates a random local secret in `.env`, which is ignored by Git. Never share this file. `.env.example` lists the variables. No weather API key is needed for the educational Open-Meteo endpoint. Review Open-Meteo licensing before commercial deployment.

## Demo
Create a quote for a fictional customer, choose Mulching, 4 hours, $100 materials, Auburn and tomorrow. Expected price: $440 (300 + 115 + 25). Check forecast, update status to Accepted, return to dashboard, export CSV, restart to confirm persistence. The forecast requires internet and a date within 15 days. If unavailable, a friendly error appears. CSV export is a separate working integration path.

## Architecture
Browser: `templates/` Jinja pages inherit `base.html`; `static/style.css` makes them responsive; `static/app.js` provides live calculations and input checks. Application: `app.py` receives GET/POST requests, validates input, calculates authoritative estimates and calls the external weather API. Data: SQLite `quotes.db` is created automatically. INSERT saves quotes, SELECT retrieves them, UPDATE changes status. See `architecture.svg` for the graphic.

## Security and scope
Server-side validation, parameterized SQL, Jinja escaping, signed sessions, CSRF tokens, timeout and friendly errors, CSV formula escaping, no secrets committed. This is a localhost single-user educational prototype, not a production system. Before deployment add authentication, authorization, HTTPS, production hosting, data backups, and a licensed commercial forecast service if required. Use fictional customer data in the demonstration.

## Submission
Create a NEW GitHub repository named fieldquote. Do not upload .env or quotes.db. From the project folder, run `git init`, `git add .`, `git status` (verify .env is absent), `git commit -m "Initial FieldQuote project"`, `git branch -M main`, `git remote add origin YOUR_NEW_REPOSITORY_URL`, and `git push -u origin main`. Make the repository public or add your instructor. Record an 8–12 minute video using VIDEO_GUIDE.md. Submit both links and the verified checklist.
