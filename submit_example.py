
import requests, random, time, datetime

URL = 'http://127.0.0.1:5000/submit_usage'
apps = [
    ('YouTube','entertainment'),
    ('WhatsApp','communication'),
    ('Instagram','social'),
    ('Google Classroom','education'),
    ('Gmail','communication'),
    ('PUBG','gaming'),
    ('Khan Academy','education')
]

def send_event(app, category, seconds):
    payload = {
        'app_name': app,
        'category': category,
        'duration_seconds': seconds,
        'timestamp': datetime.datetime.utcnow().isoformat()
    }
    r = requests.post(URL, json=payload)
    print(r.json())

if __name__ == '__main__':
    # simulate 20 events
    for _ in range(20):
        app, cat = random.choice(apps)
        secs = random.randint(30, 1800)
        send_event(app, cat, secs)
        time.sleep(0.1)
