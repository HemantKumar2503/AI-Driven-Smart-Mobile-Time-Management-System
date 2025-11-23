
from flask import Flask, request, jsonify, render_template, redirect, url_for
import sqlite3, os, json, pickle, datetime
from model import ensure_model, predict_excessive, train_model_if_needed, prepare_synthetic_data
from pathlib import Path

DB = 'usage.db'
MODEL = 'model.pkl'
app = Flask(__name__)
BASE = Path(__file__).parent

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS usage_events
                   (id INTEGER PRIMARY KEY AUTOINCREMENT, app_name TEXT, category TEXT, duration_seconds INTEGER, timestamp TEXT)''')
    conn.commit()
    conn.close()

@app.route('/submit_usage', methods=['POST'])
def submit_usage():
    data = request.get_json()
    # expected: { "app_name": "YouTube", "category": "entertainment", "duration_seconds": 600, "timestamp": "2025-11-23T12:00:00" }
    if not data:
        return jsonify({"error":"expected JSON body"}), 400
    app_name = data.get('app_name')
    category = data.get('category','other')
    duration = int(data.get('duration_seconds',0))
    ts = data.get('timestamp', datetime.datetime.utcnow().isoformat())
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO usage_events (app_name, category, duration_seconds, timestamp) VALUES (?, ?, ?, ?)",
                (app_name, category, duration, ts))
    conn.commit()
    conn.close()
    # run model prediction on recent day totals
    try:
        pred = predict_excessive()
    except Exception as e:
        pred = {"error": str(e)}
    return jsonify({"status":"ok", "prediction": pred})

@app.route('/dashboard')
def dashboard():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT app_name, category, SUM(duration_seconds) AS total_seconds FROM usage_events GROUP BY app_name, category ORDER BY total_seconds DESC LIMIT 50")
    rows = cur.fetchall()
    # total today
    cur.execute("SELECT SUM(duration_seconds) FROM usage_events")
    total = cur.fetchone()[0] or 0
    conn.close()
    return render_template('dashboard.html', rows=rows, total=total)

@app.route('/train_model')
def train_model():
    # trains model on synthetic data (demo). In production, replace with real user data and retraining pipeline.
    train_model_if_needed()
    return redirect(url_for('dashboard'))

@app.route('/')
def index():
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    init_db()
    ensure_model()
    app.run(debug=True)
