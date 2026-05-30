import os
import json
import sqlite3
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from backend.simulator import run_simulator_once
from backend.signal_reader import read_signals, extract_features
from backend.model import predict, load_model
from backend.classifier import classify_anomaly
from backend.explainer import analyse_window
from backend.constants import FEEDERS

DB_PATH = "logs/gridsense.db"

def init_db():
    os.makedirs("logs", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            feeder_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            anomaly_score REAL NOT NULL,
            explanation TEXT NOT NULL,
            features TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_event(result):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO events 
        (timestamp, feeder_id, event_type, severity, anomaly_score, explanation, features)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        result["feeder_id"],
        result["event_type"],
        result["severity"],
        result["anomaly_score"],
        result["explanation"],
        json.dumps(result["features"])
    ))
    conn.commit()
    conn.close()

def run_pipeline():
    """Runs every 10 seconds — loops over all 6 feeders"""
    model, scaler = load_model()
    if not model:
        print("Model not trained yet.")
        return

    for feeder_name in FEEDERS:
        try:
            rows = read_signals(feeder_name, window=10)
            if not rows:
                continue

            features = extract_features(rows)
            if not features:
                continue

            prediction   = predict(features, model, scaler)
            anomaly      = classify_anomaly(features)
            anomaly["anomaly_score"] = prediction["anomaly_score"]

            print(f"[DEBUG] {feeder_name} → {anomaly['event_type']} | sags:{features['sag_count']} | cur:{features['current_mean']:.0f} | vdev:{features['voltage_deviation']:.4f}")
            result = analyse_window(feeder_name, features, anomaly)
            save_event(result)

            status = "ANOMALY" if prediction["is_anomaly"] else "normal"
            print(f"[{datetime.now().strftime('%H:%M:%S')}] {feeder_name} — {status} — {result['event_type']}")

        except Exception as e:
            print(f"Pipeline error on {feeder_name}: {e}")

scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler.add_job(run_simulator_once, 'interval', seconds=15)
    scheduler.add_job(run_pipeline, 'interval', seconds=10)
    scheduler.start()
    print("GridSense running — pipeline every 10 seconds.")
    yield
    scheduler.shutdown()

app = FastAPI(title="GridSense API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"status": "GridSense is running"}

@app.get("/events")
def get_events(limit: int = 50):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, timestamp, feeder_id, event_type, severity, 
               anomaly_score, explanation, features
        FROM events ORDER BY timestamp DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r[0], "timestamp": r[1], "feeder_id": r[2],
            "event_type": r[3], "severity": r[4],
            "anomaly_score": r[5], "explanation": r[6],
            "features": json.loads(r[7])
        }
        for r in rows
    ]

@app.get("/stats")
def get_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM events WHERE severity != 'none'")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM events WHERE severity = 'high'")
    high = cursor.fetchone()[0]
    cursor.execute("""
        SELECT feeder_id, COUNT(*) as count FROM events 
        WHERE severity != 'none'
        GROUP BY feeder_id ORDER BY count DESC
    """)
    by_feeder = [{"feeder": r[0], "count": r[1]} for r in cursor.fetchall()]
    conn.close()
    return {"total_anomalies": total, "high_severity": high, "by_feeder": by_feeder}