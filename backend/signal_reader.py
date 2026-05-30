import csv
import numpy as np
from backend.constants import NOMINAL_VOLTAGE_V, NOMINAL_FREQ_HZ

CSV_FILE = "logs/feeder_data.csv"

def read_signals(feeder_name, window=10):
    """
    Read last `window` rows for a specific feeder.
    Mirrors read_logs() in LogLens — same idea, different format.
    """
    try:
        with open(CSV_FILE, "r") as f:
            rows = list(csv.reader(f))

        # Filter rows for this feeder only
        feeder_rows = [r for r in rows if len(r) == 7 and r[1] == feeder_name]
        return feeder_rows[-window:] if len(feeder_rows) >= window else None

    except FileNotFoundError:
        return None

def extract_features(rows):
    """
    Extract 6 electrical features from a window of readings.
    Mirrors extract_features() in LogLens — same 6-feature pattern,
    different domain.
    """
    if not rows:
        return None

    # Skip OPEN rows (zero readings) — they'd skew the features
    active_rows = [r for r in rows if r[6] == "CLOSED"]
    if len(active_rows) < 5:
        return None

    voltages = [float(r[2]) for r in active_rows]
    currents = [float(r[3]) for r in active_rows]
    freqs    = [float(r[4]) for r in active_rows]
    thds     = [float(r[5]) for r in active_rows]

    return {
        "voltage_deviation": round(
            abs(np.mean(voltages) - NOMINAL_VOLTAGE_V) / NOMINAL_VOLTAGE_V, 4
        ),
        "voltage_std":       round(np.std(voltages), 2),
        "thd_mean":          round(np.mean(thds), 3),
        "freq_deviation":    round(abs(np.mean(freqs) - NOMINAL_FREQ_HZ), 4),
        "current_mean":      round(np.mean(currents), 2),
        "sag_count":         sum(1 for v in voltages if v < 0.9 * NOMINAL_VOLTAGE_V)
    }