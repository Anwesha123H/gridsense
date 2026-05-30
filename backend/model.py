import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os

# Only change from LogLens — new feature names
FEATURE_COLUMNS = [
    "voltage_deviation",
    "voltage_std",
    "thd_mean",
    "freq_deviation",
    "current_mean",
    "sag_count"
]

def train_model(feature_list, contamination=0.15):
    df = pd.DataFrame(feature_list, columns=FEATURE_COLUMNS)
    scaler = StandardScaler()
    scaled = scaler.fit_transform(df)
    model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
    model.fit(scaled)

    os.makedirs("backend/model_files", exist_ok=True)
    with open("backend/model_files/model.pkl", "wb") as f:
        pickle.dump(model, f)
    with open("backend/model_files/scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)

    print(f"Model trained on {len(feature_list)} samples.")
    return model, scaler

def predict(features, model, scaler):
    # Identical to LogLens
    df = pd.DataFrame([features], columns=FEATURE_COLUMNS)
    scaled = scaler.transform(df)
    prediction = model.predict(scaled)
    score = model.decision_function(scaled)
    return {
        "is_anomaly": prediction[0] == -1,
        "anomaly_score": float(-score[0])
    }

def generate_training_data(n_samples=500):
    """Generate normal readings to train the model on"""
    from backend.simulator import generate_normal_reading
    from backend.constants import FEEDERS
    import random

    training_data = []
    feeder_names = list(FEEDERS.keys())

    for _ in range(n_samples):
        feeder_name = random.choice(feeder_names)
        props = FEEDERS[feeder_name]

        # Simulate a window of 20 normal readings
        voltages, currents, freqs, thds = [], [], [], []
        for _ in range(20):
            v, c, f, t = generate_normal_reading(feeder_name, props)
            voltages.append(v); currents.append(c)
            freqs.append(f); thds.append(t)

        from backend.constants import NOMINAL_VOLTAGE_V, NOMINAL_FREQ_HZ
        features = {
            "voltage_deviation": abs(np.mean(voltages) - NOMINAL_VOLTAGE_V) / NOMINAL_VOLTAGE_V,
            "voltage_std":       np.std(voltages),
            "thd_mean":          np.mean(thds),
            "freq_deviation":    abs(np.mean(freqs) - NOMINAL_FREQ_HZ),
            "current_mean":      np.mean(currents),
            "sag_count":         sum(1 for v in voltages if v < 0.9 * NOMINAL_VOLTAGE_V)
        }
        training_data.append([features[col] for col in FEATURE_COLUMNS])

    return training_data

def load_model():
    # Identical to LogLens
    try:
        with open("backend/model_files/model.pkl", "rb") as f:
            model = pickle.load(f)
        with open("backend/model_files/scaler.pkl", "rb") as f:
            scaler = pickle.load(f)
        return model, scaler
    except FileNotFoundError:
        return None, None
    
if __name__ == "__main__":
    print("Generating training data...")
    training_data = generate_training_data(500)
    print("Training model...")
    model, scaler = train_model(training_data)
    print("Done.")