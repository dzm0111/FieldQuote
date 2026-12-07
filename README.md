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

