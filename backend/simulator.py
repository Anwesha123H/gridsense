import random
import csv
import os
from datetime import datetime
from backend.constants import FEEDERS, NOMINAL_VOLTAGE_V, NOMINAL_FREQ_HZ, \
                               FREQ_OBSERVED_MIN, FREQ_OBSERVED_MAX, OC_THRESHOLD_A

CSV_FILE = "logs/feeder_data.csv"

# Track feeder trip state across calls
# {feeder_name: cycles_remaining_open}
_trip_state = {name: 0 for name in FEEDERS}

def fault_probability(distance_km):
    """Longer feeders trip more often — real distribution network behavior"""
    return min(0.05 + (distance_km / 200), 0.25)

def generate_normal_reading(feeder_name, props):
    """Normal operating window — mirrors generate_normal_log() in LogLens"""
    voltage  = round(random.uniform(0.95, 1.05) * NOMINAL_VOLTAGE_V, 1)
    current  = round(props["base_load_A"] * random.uniform(0.85, 1.15), 1)
    freq     = round(random.uniform(FREQ_OBSERVED_MIN, FREQ_OBSERVED_MAX), 3)
    thd      = round(random.uniform(0.5, 4.0), 2)
    return voltage, current, freq, thd

def generate_fault_reading(feeder_name, props):
    """Fault window — mirrors generate_brute_force_log() / generate_spike_log()"""
    fault_type = random.choices(
        ["sag", "swell", "harmonic", "overcurrent", "earth_fault"],
        weights=[0.35, 0.15, 0.20, 0.20, 0.10]
    )[0]

    if fault_type == "sag":
        voltage = round(random.uniform(0.70, 0.89) * NOMINAL_VOLTAGE_V, 1)
        current = round(props["base_load_A"] * random.uniform(1.1, 1.5), 1)
        freq    = round(random.uniform(49.7, 50.2), 3)
        thd     = round(random.uniform(2.0, 6.0), 2)

    elif fault_type == "swell":
        voltage = round(random.uniform(1.10, 1.20) * NOMINAL_VOLTAGE_V, 1)
        current = round(props["base_load_A"] * random.uniform(0.6, 0.9), 1)
        freq    = round(random.uniform(49.8, 50.2), 3)
        thd     = round(random.uniform(2.0, 5.0), 2)

    elif fault_type == "harmonic":
        voltage = round(random.uniform(0.95, 1.05) * NOMINAL_VOLTAGE_V, 1)
        current = round(props["base_load_A"] * random.uniform(0.9, 1.2), 1)
        freq    = round(random.uniform(49.9, 50.1), 3)
        thd     = round(random.uniform(8.0, 20.0), 2)

    elif fault_type == "overcurrent":
        voltage = round(random.uniform(0.85, 0.95) * NOMINAL_VOLTAGE_V, 1)
        current = round(OC_THRESHOLD_A * random.uniform(1.0, 1.5), 1)
        freq    = round(random.uniform(49.6, 49.9), 3)
        thd     = round(random.uniform(3.0, 7.0), 2)

    else:  # earth_fault
        voltage = round(random.uniform(0.60, 0.80) * NOMINAL_VOLTAGE_V, 1)
        current = round(props["base_load_A"] * random.uniform(1.5, 2.5), 1)
        freq    = round(random.uniform(49.5, 49.8), 3)
        thd     = round(random.uniform(5.0, 12.0), 2)

    return voltage, current, freq, thd

def run_simulator_once():
    """
    Called every 5 seconds by the scheduler — mirrors run_simulator_once() in LogLens.
    Writes one row per feeder to the CSV file.
    """
    os.makedirs("logs", exist_ok=True)
    timestamp = datetime.now().isoformat()

    for feeder_name, props in FEEDERS.items():
        # Dynamic feeder status — inspired by real Jorhat FDR-1 outage, 25 May 2026
        if _trip_state[feeder_name] > 0:
            # Feeder is currently open (tripped)
            _trip_state[feeder_name] -= 1
            voltage, current, freq, thd = 0.0, 0.0, 0.0, 0.0
            status = "OPEN"
        else:
            is_fault = random.random() < fault_probability(props["distance_km"])
            if is_fault:
                voltage, current, freq, thd = generate_fault_reading(feeder_name, props)
                # Occasionally cause a trip (sustained fault)
                if random.random() < 0.2:
                    _trip_state[feeder_name] = 3   # open for 3 cycles then reclose
                status = "CLOSED"
            else:
                voltage, current, freq, thd = generate_normal_reading(feeder_name, props)
                status = "CLOSED"

        row = [timestamp, feeder_name, voltage, current, freq, thd, status]
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(row)