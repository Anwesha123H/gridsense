# ================================================================
# GridSense — Garmur GSS Calibration Constants
# All values from field observations, May 2026
# ================================================================

NOMINAL_VOLTAGE_V        = 33000
ACTUAL_BUS_VOLTAGE_V     = 32439       # 98.3% — Murmuria FDR meter, 29 May 2026
NOMINAL_FREQ_HZ          = 50.0
FREQ_OBSERVED_MIN        = 49.950      # Jorhat FDR-1, 29 May 2026
FREQ_OBSERVED_MAX        = 49.976
POWER_FACTOR             = 0.997       # TR-1 HV meter, 29 May 2026
TRANSFORMER_RATED_LV_A   = 437.39     # Technical Associates nameplate, tap 09
OC_THRESHOLD_A           = 437.39 * 1.2   # = 524.87A
CB_NORMAL_CURRENT_A      = 1250       # Crompton Greaves GCB nameplate
AUTORECLOSE_CYCLES       = 3          # 3 × 10s = 30s before reclose attempt

FEEDERS = {
    "Jorhat-I":          {"distance_km": 14,   "base_load_A": 85},
    "Jorhat-II":         {"distance_km": 10,   "base_load_A": 75},
    "Jorhat-III":        {"distance_km": 8,    "base_load_A": 70},
    "Garmur":            {"distance_km": 0.05, "base_load_A": 20},
    "Kakojan-Kalakhowa": {"distance_km": 19,   "base_load_A": 95},
    "Murmuria":          {"distance_km": 10,   "base_load_A": 72},
}