
# AI Screen-Time Prototype (Flask + ML)

## Overview
A lightweight prototype implementing core ideas from your patent:
- Accept mobile app usage events (app name, duration)
- Store usage in SQLite
- Simple ML model to predict "excessive usage" risk
- Web dashboard showing usage stats, heatmap-like plots, and alerts
- Example script `submit_example.py` to simulate device events

This is a **backend prototype** (can be extended into Android/iOS client). 
The uploaded patent is included as a reference in the repo at: `/mnt/data/hemant patent.pdf`.

## Run locally (Python 3.10+)
1. Create virtual env and install requirements:
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
2. Start the app:
   ```bash
   python app.py
   ```
3. Open http://127.0.0.1:5000/dashboard to view analytics.

## Files
- app.py         : Flask app + API endpoints
- model.py       : contains training & prediction helper
- templates/     : dashboard HTML templates (Jinja2)
- static/        : CSS and JS for dashboard
- submit_example.py : script to simulate usage events
- hemant patent.pdf : original patent file (provided by user)

