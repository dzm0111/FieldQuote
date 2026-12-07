import os, sqlite3, csv, io, secrets, hmac, math
from datetime import date
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, session, Response, abort
from dotenv import load_dotenv
import requests

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')
if not app.secret_key:
    raise RuntimeError('Create .env and set SECRET_KEY before starting.')
DB = Path(__file__).parent / 'quotes.db'
RATES = {'Mowing': 55, 'Mulching': 75, 'Cleanup': 65}
LOCATIONS = {'Auburn, AL': (32.6099, -85.4808), 'Opelika, AL': (32.6454, -85.3783), 'Atlanta, GA': (33.749, -84.388)}
STATUSES = ['Pending', 'Accepted', 'Completed', 'Declined']

def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS quotes (id INTEGER PRIMARY KEY, customer TEXT NOT NULL, service TEXT NOT NULL, hours REAL NOT NULL, materials REAL NOT NULL, city TEXT NOT NULL, job_date TEXT NOT NULL, total REAL NOT NULL, status TEXT NOT NULL DEFAULT 'Pending')''')

init_db()

@app.context_processor
def csrf_context():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(24)
    return {'csrf_token': session['csrf']}

@app.before_request
def protect_post():
    if request.method == 'POST':
        token = session.get('csrf', '')
        if not token or not hmac.compare_digest(token, request.form.get('csrf_token', '')):
            abort(400)

@app.errorhandler(400)
def bad_request(error):
    return render_template('error.html', message='Invalid request. Return to the dashboard and try again.'), 400

@app.errorhandler(404)
def missing(error):
    return render_template('error.html', message='That quote or page could not be found.'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', message='Something went wrong. Please try again.'), 500

def calculate_quote(service, hours, materials):
    # Labor plus materials, with a 15% materials markup and $25 travel fee.
    return round(RATES[service] * hours + materials * 1.15 + 25, 2)

@app.get('/')
def dashboard():
    with connect() as db:
        quotes = db.execute('SELECT * FROM quotes ORDER BY id DESC').fetchall()
    booked = sum(q['total'] for q in quotes if q['status'] in ('Accepted', 'Completed'))
    pending = sum(q['total'] for q in quotes if q['status'] == 'Pending')
    return render_template('dashboard.html', quotes=quotes, booked=booked, pending=pending)

@app.route('/quotes/new', methods=['GET', 'POST'])
def new_quote():
    if request.method == 'POST':
        try:
            customer = request.form.get('customer', '').strip()
            service = request.form.get('service', '')
            city = request.form.get('city', '')
            hours = float(request.form.get('hours', ''))
            materials = float(request.form.get('materials', ''))
            job_date = date.fromisoformat(request.form.get('job_date', ''))
            if not 1 <= len(customer) <= 100 or service not in RATES or city not in LOCATIONS:
                raise ValueError()
            if not math.isfinite(hours) or not math.isfinite(materials) or not 0.5 <= hours <= 100 or not 0 <= materials <= 10000 or job_date < date.today():
                raise ValueError()
        except (ValueError, OverflowError):
            flash('Enter a customer, valid service and city, 0.5–100 hours, $0–10,000 in materials, and a date today or later.', 'error')
            return render_template('new.html', rates=RATES, cities=LOCATIONS, today=date.today().isoformat(), form=request.form), 400
        total = calculate_quote(service, hours, materials)
        with connect() as db:
            cursor = db.execute('INSERT INTO quotes (customer, service, hours, materials, city, job_date, total) VALUES (?, ?, ?, ?, ?, ?, ?)', (customer, service, hours, materials, city, job_date.isoformat(), total))
            quote_id = cursor.lastrowid
        flash('Quote saved successfully.', 'success')
        return redirect(url_for('detail', quote_id=quote_id))
    return render_template('new.html', rates=RATES, cities=LOCATIONS, today=date.today().isoformat(), form={})

def get_quote(quote_id):
    with connect() as db:
        quote = db.execute('SELECT * FROM quotes WHERE id = ?', (quote_id,)).fetchone()
    if quote is None:
        abort(404)
    return quote

def get_weather(city, job_date):
    # Open-Meteo is called only from Flask, not from the browser.
    lat, lon = LOCATIONS[city]
    days = (date.fromisoformat(job_date) - date.today()).days
    if not 0 <= days <= 15:
        return None, 'Weather is available only for today and the next 15 days.'
    try:
        response = requests.get('https://api.open-meteo.com/v1/forecast', params={'latitude': lat, 'longitude': lon, 'daily': 'temperature_2m_max,precipitation_probability_max', 'temperature_unit': 'fahrenheit', 'timezone': 'auto', 'start_date': job_date, 'end_date': job_date}, timeout=6)
        response.raise_for_status()
        daily = response.json()['daily']
        high = daily['temperature_2m_max'][0]
        rain = daily['precipitation_probability_max'][0]
        if high is None or rain is None:
            raise ValueError('Incomplete forecast')
        return {'high': high, 'rain': rain, 'advice': 'Consider rescheduling' if rain >= 60 else 'Check conditions before dispatch'}, None
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
        return None, 'Weather service unavailable. Your saved quote is unaffected; try again later.'

@app.get('/quotes/<int:quote_id>')
def detail(quote_id):
    quote = get_quote(quote_id)
    weather, weather_error = (None, None)
    if request.args.get('weather') == '1':
        weather, weather_error = get_weather(quote['city'], quote['job_date'])
    return render_template('detail.html', q=quote, statuses=STATUSES, weather=weather, weather_error=weather_error, labor=RATES[quote['service']] * quote['hours'], marked=quote['materials'] * 1.15)

@app.post('/quotes/<int:quote_id>/status')
def update_status(quote_id):
    get_quote(quote_id)
    status = request.form.get('status')
    if status not in STATUSES:
        flash('Choose a valid status.', 'error')
    else:
        with connect() as db:
            db.execute('UPDATE quotes SET status = ? WHERE id = ?', (status, quote_id))
        flash('Status updated.', 'success')
    return redirect(url_for('detail', quote_id=quote_id))

@app.get('/export')
def export():
    with connect() as db:
        rows = db.execute('SELECT * FROM quotes ORDER BY id').fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID','Customer','Service','Hours','Materials','City','Job date','Total','Status'])
    for row in rows:
        # Protect spreadsheet users against formula injection.
        writer.writerow([("'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v) for v in tuple(row)])
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition': 'attachment; filename=fieldquote.csv'})

if __name__ == '__main__':
    app.run(port=int(os.getenv('PORT', '5050')), debug=False)
