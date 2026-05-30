import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def generate_explanation(feeder_name, features, event_type, anomaly_score):
    prompt = f"""
You are a power systems engineer at a 132/33kV grid substation explaining 
an alert to a substation operator.

Feeder: {feeder_name} (33kV outgoing feeder, Garmur GSS, AEGCL)
Fault type: {event_type}
Anomaly score: {anomaly_score:.3f}
Voltage deviation: {features['voltage_deviation']*100:.1f}% from 33kV nominal
THD: {features['thd_mean']:.1f}%
Frequency deviation: {features['freq_deviation']:.3f} Hz from 50Hz
Current: {features['current_mean']:.1f}A (rated: 437.39A)
Voltage sags in window: {features['sag_count']}

Write exactly 2 sentences:
1. What this pattern indicates physically on the feeder
2. Recommended immediate action for the operator

Be specific. Reference feeder name. Use substation terminology.
"""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150
    )
    return response.choices[0].message.content.strip()

def get_severity(event_type, anomaly_score):
    if event_type == "Normal":
        return "none"
    severity_map = {
        "Earth Fault (67N)":             "high",
        "Directional Overcurrent (67N)": "high",
        "Voltage Sag":                   "medium",
        "Harmonic Distortion":           "medium",
        "Voltage Swell":                 "medium",
        "Frequency Deviation":           "low",
    }
    return severity_map.get(event_type, "low")

def analyse_window(feeder_name, features, anomaly_result):
    event_type   = anomaly_result["event_type"]
    anomaly_score = anomaly_result.get("anomaly_score", 0.0)
    severity     = get_severity(event_type, anomaly_score)

    if event_type == "Normal":
        return {
            "feeder_id":    feeder_name,
            "event_type":   event_type,
            "severity":     severity,
            "anomaly_score": anomaly_score,
            "explanation":  "All parameters within normal operating range.",
            "features":     features
        }

    explanation = generate_explanation(feeder_name, features, event_type, anomaly_score)

    return {
        "feeder_id":    feeder_name,
        "event_type":   event_type,
        "severity":     severity,
        "anomaly_score": anomaly_score,
        "explanation":  explanation,
        "features":     features
    }