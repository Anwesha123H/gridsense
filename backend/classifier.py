from backend.constants import NOMINAL_VOLTAGE_V, OC_THRESHOLD_A

def classify_anomaly(features):
    """
    Rule-based fault classifier — thresholds derived from Garmur GSS
    equipment nameplates and relay protection settings.
    
    Mirrors rule_based_check() in LogLens classifier, but electrical domain.
    No HuggingFace needed — electrical rules are precise unlike log text.
    """
    vd   = features["voltage_deviation"]
    thd  = features["thd_mean"]
    freq = features["freq_deviation"]
    cur  = features["current_mean"]
    sags = features["sag_count"]
    
    # Earth fault
    if vd > 0.15 and cur > 350:
        return {"event_type": "Earth Fault (67N)", "severity": "high"}

    # Overcurrent
    if cur > 400:
        return {"event_type": "Directional Overcurrent (67N)", "severity": "high"}

    # Harmonic distortion
    if thd > 6.0:
        return {"event_type": "Harmonic Distortion", "severity": "medium"}

    # Frequency deviation
    if freq > 0.15:
        return {"event_type": "Frequency Deviation", "severity": "low"}

    # Voltage swell
    if vd > 0.08 and features["voltage_std"] > 1000:
        return {"event_type": "Voltage Swell", "severity": "medium"}

    # Voltage sag — last so others get priority
    if sags >= 1 or vd > 0.07:
        return {"event_type": "Voltage Sag", "severity": "high" if sags >= 3 else "medium"}

    return {"event_type": "Normal", "severity": "none"}