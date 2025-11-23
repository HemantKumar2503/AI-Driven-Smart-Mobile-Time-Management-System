
import os, pickle, datetime
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

MODEL_FILE = 'model.pkl'
DB = 'usage.db'

def prepare_synthetic_data(n=1000, seed=42):
    # Create synthetic user-days: features = [total_seconds, num_apps, pct_nonproductive]
    rng = np.random.RandomState(seed)
    total_seconds = rng.normal(2*3600, 1.5*3600, size=n).clip(0, 10*3600)  # avg 2 hours
    num_apps = rng.poisson(6, size=n).clip(1,20)
    pct_nonprod = rng.beta(2,5, size=n)  # fraction
    # label: excessive if total_seconds > 4 hours (14400) OR high pct_nonprod & high total
    label = ((total_seconds > 4*3600) | ((pct_nonprod>0.6) & (total_seconds>2.5*3600))).astype(int)
    df = pd.DataFrame({
        'total_seconds': total_seconds.astype(int),
        'num_apps': num_apps,
        'pct_nonprod': pct_nonprod,
        'label': label
    })
    return df

def train_model_if_needed():
    if os.path.exists(MODEL_FILE):
        print('Model exists. Skipping training.')
        return
    df = prepare_synthetic_data(2000)
    X = df[['total_seconds','num_apps','pct_nonprod']]
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2, random_state=0)
    clf = RandomForestClassifier(n_estimators=100, random_state=0)
    clf.fit(X_train, y_train)
    with open(MODEL_FILE,'wb') as f:
        pickle.dump(clf, f)
    print('Model trained and saved.')

def ensure_model():
    if not os.path.exists(MODEL_FILE):
        train_model_if_needed()

def predict_excessive():
    # Aggregate usage from DB for most recent day and predict
    import sqlite3
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT SUM(duration_seconds) FROM usage_events")
    total = cur.fetchone()[0] or 0
    cur.execute("SELECT COUNT(DISTINCT app_name) FROM usage_events")
    num_apps = cur.fetchone()[0] or 1
    cur.execute("SELECT SUM(duration_seconds) FROM usage_events WHERE category IN ('social','entertainment','gaming')")
    nonprod = cur.fetchone()[0] or 0
    conn.close()
    pct_nonprod = nonprod / total if total>0 else 0.0
    feat = [[int(total), int(num_apps), float(pct_nonprod)]]
    with open(MODEL_FILE,'rb') as f:
        clf = pickle.load(f)
    pred = clf.predict(feat)[0]
    prob = clf.predict_proba(feat).tolist()[0]
    return {'predicted_excessive': bool(pred), 'probabilities': prob, 'features': {'total_seconds': int(total),'num_apps':int(num_apps),'pct_nonprod':pct_nonprod}}
