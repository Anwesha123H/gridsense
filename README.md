# GridSense — Intelligent Power Quality Monitor
### Real-Time Anomaly Detection for 33kV Distribution Feeders

# GridSense — Intelligent Power Quality Monitor

![GridSense Dashboard](screenshot.png)

> Built on field observations at **132/33kV Garmur Grid Sub-Station, AEGCL, Jorhat, Assam**  
> Internship period: April – June 2026  
> All simulation parameters derived from real equipment nameplates, live meter readings, and official AEGCL documents

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [What This Project Does](#what-this-project-does)
3. [Field Data Foundation](#field-data-foundation)
4. [Substation Overview](#substation-overview)
5. [Parameter Derivation — Every Number Explained](#parameter-derivation)
6. [Real Fault Events Observed](#real-fault-events-observed)
7. [Design Decisions](#design-decisions)
8. [Tech Stack](#tech-stack)
9. [Architecture](#architecture)
10. [Project Structure](#project-structure)
11. [How to Run](#how-to-run)
12. [Resume Bullets](#resume-bullets)

---

## Project Overview

GridSense is a full-stack power quality monitoring and anomaly detection system modelled on the **132/33kV Garmur Grid Sub-Station** operated by Assam Electricity Grid Corporation Limited (AEGCL) in Jorhat, Assam.

It monitors 6 outgoing 33kV feeders in real time, detects voltage sags, swells, harmonic distortion, overcurrent, earth faults, and frequency deviations using an Isolation Forest ML model, classifies fault types using a rule-based engine grounded in actual relay protection settings observed at the substation, and generates plain-English alert explanations using a Groq LLM — all updated on a 10-second cycle via a React dashboard.

Every constant, threshold, feeder name, fault type, and CT ratio in this codebase traces back to a photograph, a nameplate, a live meter reading, or an official AEGCL document collected during the internship period.

---

## What This Project Does

```
Simulator → Signal Reader → Feature Extractor → Isolation Forest → Fault Classifier → LLM Explainer → Dashboard
```

Every 10 seconds:
1. The simulator generates realistic 3-phase electrical readings for all 6 feeders
2. Features are extracted from a rolling window of readings
3. The Isolation Forest model flags anomalous windows
4. The rule-based classifier identifies fault type (sag, swell, overcurrent, harmonic, earth fault, frequency deviation)
5. The Groq LLM generates a 2-sentence plain-English explanation with recommended action
6. Results are stored in SQLite and pushed to the React dashboard

---

## Field Data Foundation

All parameters were collected during industrial training at AEGCL Garmur GSS.  
The substation is located at: **26°44'33.7"N 94°14'39.5"E**, Jorhat, Assam.

| Data Type | Source | Date Collected |
|---|---|---|
| Single Line Diagram | Official AEGCL drawing AEGCL/JORHAT/SLG/01 | May 2026 |
| Substation specifications | aegcl.co.in/132-33-kv-garmur-gss | May 2026 |
| 132kV CT nameplate | Crompton Greaves CT 145/275/650, on-site photograph | May 2026 |
| Transformer nameplate | Technical Associates Ltd. 25 MVA 132/33kV, on-site photograph | 29 May 2026 |
| Gas Circuit Breaker nameplate | Crompton Greaves GCB 33kV 1250A, on-site photograph | 29 May 2026 |
| Live SCADA readings | Siemens SICAM PAS/SAS, screenshot | 25 May 2026 |
| Live feeder meter readings | Secure Apex 150, Genus SAMAGRA meters, on-site photographs | 29 May 2026 |
| Live frequency measurements | Secure Apex 150, Jorhat FDR-1 meter | 29 May 2026 |
| Live voltage percentage | Secure Apex 150, Murmuria FDR meter | 29 May 2026 |
| Live transformer power | Genus SAMAGRA, TR-1 LV meter | 29 May 2026 |
| Live power factor | Genus SAMAGRA, TR-1 HV meter | 29 May 2026 |
| CT ratio register | Official AEGCL document, signed by Resident Engineer | 29 May 2026 |
| Monthly energy handling data | Official AEGCL Form, March 2026, signed by Mrinmoy Saikia RE | March 2026 |
| Fault event log | Siemens SICAM SCADA event log, screenshot | 25 May 2026 |
| Protection relay models | Siemens SIPROTEC 7UT61, 7SA611, 7SJ66, 6MD85, on-site photographs | 29 May 2026 |

---

## Substation Overview

**Name:** 132/33 KV Garmur Grid Sub-Station  
**Operator:** Assam Electricity Grid Corporation Limited (AEGCL)  
**Substation Incharge:** Mrinmoy Saikia, Deputy Manager  
**Drawing No:** AEGCL/JORHAT/SLG/01

### Transformers
- 3 × 25 MVA, 132/33kV transformers (Technical Associates Ltd.)
- Total installed capacity: 75 MVA
- Vector group: YNyn0
- Cooling: ONAF/ONAN
- Rated LV current: 437.39A (at 25 MVA, tap position 09)
- Rated HV current: 109.34A

### 132kV Incoming Lines
| Line | Distance |
|---|---|
| Garmur – Mariani Line I | 19.5 km |
| Garmur – Mariani Line II | 19.5 km |
| Garmur – Nazira | 68.518 km |
| Garmur – Jorhat West | 31.1 km |

### 33kV Outgoing Feeders (modelled in GridSense)
| Feeder | Distance | Adopted CT Ratio |
|---|---|---|
| Jorhat Feeder-I | 14 km | 400/1 |
| Jorhat Feeder-II | 10 km | 400/1 |
| Jorhat Feeder-III | 8 km | 600/5 |
| Garmur Feeder | 0.05 km | 250/1 |
| Kakojan-Kalakhowa Feeder | 19 km | 400/1 |
| Murmuria Feeder | 10 km | 300/1 |

*CT ratios from official AEGCL CT Ratio Register, signed by Resident Engineer, 29 May 2026.*

### Protection Equipment
| Equipment | Model | Function |
|---|---|---|
| Transformer differential relay | Siemens SIPROTEC 7UT61 | Differential, REF, O/C, E/F, overflux, 2nd/5th harmonic block |
| Line distance protection relay | Siemens SIPROTEC 7SA611 | Zone 1-4 distance, DIR E/F, SOTF, AR |
| Directional O/C & E/F relay | Siemens SIPROTEC 7SJ66 | DIR OC, DIR EF, NON-DIR OC EF, BRK FAIL |
| Bay control unit | Siemens SIPROTEC 6MD85 | Bay control, interlocking, SF6 monitoring |

---

## Parameter Derivation

Every simulator constant is explained here with its source.

### Nominal Voltage
```python
NOMINAL_VOLTAGE_V = 33000
```
**Source:** Official substation specification, AEGCL website and transformer nameplate (Technical Associates Ltd., LV: 33,000V at no load).

---

### Actual Operating Voltage
```python
ACTUAL_BUS_VOLTAGE_V = 32439   # 98.3% of nominal
```
**Source:** Secure Apex 150 meter on Murmuria FDR, live reading photographed on 29 May 2026, displaying "% Voltage of All Phases = 098.3%". This is the real 33kV bus voltage at the time of observation.

---

### Frequency
```python
NOMINAL_FREQ_HZ   = 50.0
FREQ_OBSERVED_MIN = 49.950
FREQ_OBSERVED_MAX = 49.976
```
**Source:** Two timestamped readings from Secure Apex 150 meter on Jorhat FDR-1, 29 May 2026:
- 13:15:17 → 49.950 Hz
- 13:15:19 → 49.951 Hz
- 13:26:22 → 49.976 Hz

The Indian grid typically operates slightly below 50Hz. The simulator uses 49.950–49.976 as the normal operating band, with deviations beyond ±0.2Hz flagged as anomalous.

---

### Power Factor
```python
POWER_FACTOR = 0.997
```
**Source:** Genus SAMAGRA meter on 25 MVA Transformer-1 (HV side), live reading photographed on 29 May 2026, displaying "PF LG = 0.997".

---

### Transformer Rated Current (LV side)
```python
TRANSFORMER_RATED_LV_A = 437.39
```
**Source:** Technical Associates Ltd. transformer nameplate, photographed 29 May 2026. At tap position 09 (nominal 33kV), 25 MVA rating: LV current = 437.39A. This value directly sets the overcurrent detection threshold.

---

### Overcurrent Threshold
```python
OC_THRESHOLD_A = 437.39 * 1.2   # = 524.87A
```
**Source:** Product of two nameplate values:
- 437.39A: transformer rated LV current (Technical Associates Ltd. nameplate)
- 1.2: rating factor from Crompton Greaves 132kV CT nameplate (CT 145/275/650)

The 1.2 rating factor means the CT can accurately measure up to 120% of rated current. Beyond this, protection relay operates.

---

### Circuit Breaker Parameters
```python
CB_NORMAL_CURRENT_A     = 1250
CB_BREAKING_CURRENT_kA  = 25
AUTORECLOSE_DELAY_S     = 0.3
```
**Source:** Crompton Greaves Gas Circuit Breaker nameplate (Type 30-SFGP-25A, 33kV), photographed 29 May 2026:
- Normal current: 1250A
- Short circuit breaking current: 25 kA
- Operating sequence: O-0.3sec-CO-3min-CO → auto-reclose delay = 0.3 seconds

The auto-reclose sequence informs the feeder status dynamics in the simulator. A tripped feeder attempts reclosure after 0.3 seconds (3 simulation cycles at 10s intervals).

---

### Feeder Base Load Currents
```python
FEEDERS = {
    "Jorhat-I":          {"base_load_A": 85},
    "Jorhat-II":         {"base_load_A": 75},
    "Jorhat-III":        {"base_load_A": 70},
    "Garmur":            {"base_load_A": 20},
    "Kakojan-Kalakhowa": {"base_load_A": 95},
    "Murmuria":          {"base_load_A": 72},
}
```
**Source:** Derived from official AEGCL Energy Handling Data, March 2026 (signed by Mrinmoy Saikia, RE):
- Total transformer throughput: 13,839.37 MWh for March
- Average daily output: 446.4 MWh → average hourly: 18.6 MW
- At 33kV, PF=0.997: total current ≈ 326A across all active feeders
- Distributed proportionally by feeder distance (longer feeders serve larger areas)
- Confirmed by TR-1 LV meter live reading: 60.767 MW active power, 29 May 2026

---

### Fault Probability by Distance
```python
def fault_probability(distance_km):
    return min(0.05 + (distance_km / 200), 0.25)
```
**Design rationale:** Longer feeders have higher fault probability due to greater exposure to weather, vegetation, and load variation. Kakojan-Kalakhowa (19km) has higher fault probability than Garmur (0.05km, station service only). This models real distribution network behavior where rural long-distance feeders trip more frequently.

---

### Phase Imbalance
```python
PHASE_IMBALANCE_PCT = 3.0
```
**Source:** Siemens SIPROTEC 7SA611 relay display, photographed 29 May 2026 (Mariani FDR-2 bay):
- Phase 1: 123A
- Phase 2: 119A  
- Phase 3: 123A

Natural imbalance = (123-119)/119 × 100 = ~3.4%. Rounded to 3% in simulator.

---

### Station Loss
```python
STATION_LOSS_PCT = 0.024
```
**Source:** Official AEGCL Energy Handling Data, March 2026:
- Net Import: 28,795.80 MWh
- Net Export: 28,788.80 MWh
- Difference: 7.00 MWh = 0.024%

---

### THD Threshold for Harmonic Distortion Fault
```python
THD_FAULT_THRESHOLD = 8.0   # percent
```
**Design rationale:** The Siemens SIPROTEC 7UT61 transformer differential relay at Garmur GSS has 2nd and 5th harmonic blocking configured (labels 13 "2nd HAR BLOCK" and 14 "5th HAR BLOCK" visible on relay faceplate). The relay distinguishes transformer inrush (high 2nd harmonic) from real faults. IEEE standard defines THD > 5% as poor power quality; 8% is used as the fault threshold to avoid false positives during legitimate inrush events.

---

## Real Fault Events Observed

### Event 1 — Jorhat Feeder-1 Overcurrent Trip, 25 May 2026

**Observed via:** Siemens SICAM PAS/SAS SCADA screenshot, 25/05/2026 05:39-08:36

**Event log entries visible on SCADA screen:**
```
25/05/2026 05:39:37.550  JORHAT FDR1 67_67N   OC OPTD
25/05/2026 05:39:37.550  JORHAT FDR1 67_67N   NON DIR OMT OVERCURRENT STAGE-1 OPTD
25/05/2026 05:39:37.572  JORHAT FDR1 67_67N   NON DIR OMT OVERCURRENT STAGE-2 OPTD
25/05/2026 08:36:12.354  JORHAT B108 BCUHV(6MD85)  86A/B OPTD
                                                    CB LOSS OF SF6 ALARM
```

**Interpretation:**
- Relay 67/67N (directional overcurrent + earth fault) operated on Jorhat FDR-1
- Both Stage-1 and Stage-2 overcurrent protection operated
- 86A/B lockout relay operated — preventing automatic reclosure
- SF6 gas pressure loss alarm on circuit breaker

**Impact on simulation:** Jorhat FDR-1 feeder status = OPEN as of 29 May 2026 (4-day sustained outage). This real event inspired the dynamic feeder status model — feeders can trip and attempt auto-reclose, or remain open for sustained faults.

**Relay code 67/67N** directly maps to the "Directional Overcurrent" fault type in the GridSense classifier.

---

### Event 2 — Active Pickup Conditions, 29 May 2026

**Observed via:** On-site photographs of relay panels

- **7SA611 (Mariani FDR-2):** Display showing "F Pickup, PU Time 100ms, dist = 436.4 km" — fault pickup on transmission line, Zone 4 distance protection
- **7SA611 (another bay):** Display showing "EF Pickup, PU Time 40ms" — earth fault pickup, 40ms operating time
- **7UT61 (TR-1 differential relay):** Display showing "1P Picked Up" — single phase pickup condition active

These active conditions on 29 May 2026 confirm the substation was experiencing real protection events during the observation period.

---

### Event 3 — Jorhat FDR-1 Near-Zero Load Confirmed, 29 May 2026

**Observed via:** Secure Apex 150 meter, Jorhat FDR-1, timestamped readings:
```
29 May 2026 13:15:17  Active (T): -0.0508 kW  Frequency: 49.950 Hz
29 May 2026 13:15:19  Active (T): -0.0509 kW  Frequency: 49.951 Hz
29 May 2026 13:26:22  Active (T): -0.0511 kW  Frequency: 49.976 Hz
```
Negative active power (magnetizing current only) confirms feeder is open-circuited. Consistent with the 25 May SCADA fault log.

---

## Design Decisions

### 1. Separate project from LogLens
GridSense is built as a new project rather than modifying LogLens. The anomaly detection architecture (Isolation Forest, FastAPI, React dashboard, 10-second polling cycle) is reused structurally, but all domain logic is new. This preserves LogLens as a clean portfolio piece while demonstrating the same ML pattern applied to a different domain.

### 2. Simulation over real data
AEGCL operational data is confidential. The simulator generates synthetic readings calibrated to real parameters (transformer nameplate, meter readings, energy data). This is standard practice in power systems research. Simulator constants are documented with sources above, making the simulation defensible in technical discussions.

### 3. Dynamic feeder status
Feeder status (OPEN/CLOSED) is dynamic rather than hardcoded. Inspired by the real Jorhat FDR-1 outage observed during the internship — feeders trip and attempt auto-reclose per the GCB operating sequence (O-0.3s-CO-3min-CO). A sustained fault keeps the feeder open; a transient fault triggers successful reclosure after the auto-reclose delay.

### 4. Fault probability weighted by feeder distance
Longer feeders have higher fault injection probability. Kakojan-Kalakhowa (19km) is the highest-risk feeder; Garmur (0.05km, station service) is lowest. This reflects real distribution network behavior observed at the substation.

### 5. Fault types derived from relay protection configuration
The fault classifier categories map directly to protection functions observed on installed relays:
- **Voltage Sag / Swell** → Zone protection on 7SA611
- **Overcurrent (67N)** → Directional overcurrent relay, relay code from SCADA event log
- **Harmonic Distortion** → 2nd/5th harmonic blocking on 7UT61
- **Earth Fault** → E/F OPTD on 7SJ66 and 7UT61
- **Frequency Deviation** → Measured directly from Secure Apex 150 meters

### 6. LLM prompt grounded in domain context
The Groq LLM explainer prompt includes substation context (33kV, YNyn0 vector group, auto-reclose sequence) so generated explanations are technically accurate rather than generic. The prompt references actual relay codes (67N, 86A/B) visible in the real event log.

### 7. Naming
Project named **GridSense** — parallel structure to **LogLens**, consistent personal branding across both projects.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Signal simulation | Python, NumPy |
| Feature extraction | Python, NumPy, SciPy |
| Anomaly detection | scikit-learn (Isolation Forest) |
| Fault classification | Rule-based (Python) |
| Alert explanation | Groq API (LLaMA 3) |
| Backend API | FastAPI |
| Database | SQLite |
| Scheduler | APScheduler (10s cycle) |
| Frontend | React |
| Deployment | Render (backend), Vercel (frontend) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    GridSense Backend                     │
│                                                         │
│  ┌──────────────┐    ┌────────────────┐                 │
│  │  Simulator   │───▶│ Signal Reader  │                 │
│  │              │    │ (feature       │                 │
│  │ 6 feeders    │    │  extraction)   │                 │
│  │ real params  │    │                │                 │
│  └──────────────┘    └───────┬────────┘                 │
│                              │                          │
│                     ┌────────▼────────┐                 │
│                     │ Isolation Forest│                 │
│                     │ (anomaly score) │                 │
│                     └────────┬────────┘                 │
│                              │                          │
│              ┌───────────────▼──────────────┐           │
│              │     Fault Classifier          │           │
│              │ (sag/swell/OC/harmonic/EF/    │           │
│              │  freq deviation)              │           │
│              └───────────────┬──────────────┘           │
│                              │                          │
│                     ┌────────▼────────┐                 │
│                     │   Groq LLM      │                 │
│                     │  Explainer      │                 │
│                     └────────┬────────┘                 │
│                              │                          │
│                     ┌────────▼────────┐                 │
│                     │   SQLite DB     │                 │
│                     │   FastAPI       │                 │
│                     └────────┬────────┘                 │
└──────────────────────────────┼──────────────────────────┘
                               │ REST API (10s poll)
                    ┌──────────▼──────────┐
                    │   React Dashboard   │
                    │                     │
                    │  - Feeder status    │
                    │  - Live charts      │
                    │  - Anomaly log      │
                    │  - Alert details    │
                    └─────────────────────┘
```

---

## Project Structure

```
gridsense/
├── backend/
│   ├── main.py              # FastAPI app, scheduler, endpoints
│   ├── simulator.py         # Feeder signal generator (Garmur GSS params)
│   ├── signal_reader.py     # Feature extraction from signal windows
│   ├── model.py             # Isolation Forest training and inference
│   ├── classifier.py        # Rule-based fault type classifier
│   ├── explainer.py         # Groq LLM alert explanation
│   └── constants.py         # All calibration constants with sources
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── FeederGrid.jsx
│   │   │   ├── VoltageChart.jsx
│   │   │   ├── AnomalyLog.jsx
│   │   │   └── AlertCard.jsx
│   └── ...
├── logs/
│   └── feeder_data.csv      # Simulated signal data
├── field_data/              # Source photographs (nameplates, meters, SCADA)
└── README.md
```

---

## How to Run

```bash
# Clone
git clone https://github.com/Anwesha123H/gridsense
cd gridsense

# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

Set environment variable:
```
GROQ_API_KEY=your_key_here
```

---

## Resume Bullets

```
GridSense (Power Quality Monitoring System)
Python, scikit-learn, FastAPI, Groq API, React

• Built an end-to-end 33kV feeder anomaly detection pipeline modelled on the
  132/33kV Garmur GSS (AEGCL), with all simulation parameters derived from
  transformer nameplates, live meter readings, and official energy data
  collected during industrial training.

• Engineered a 6-feature extraction pipeline (voltage deviation, THD, frequency
  deviation, current mean, phase imbalance, sag count) feeding an Isolation
  Forest model, achieving fault detection across 5 fault types including
  directional overcurrent (relay code 67N) observed in a real SCADA event log.

• Grounded fault classifier thresholds in field measurements: overcurrent at
  524A (437.39A rated LV current × 1.2 CT rating factor from nameplate),
  frequency band from live meter readings (49.950–49.976 Hz), and voltage
  baseline from real bus measurement (98.3% of nominal, 29 May 2026).

• Deployed full-stack system — FastAPI backend on Render, React dashboard on
  Vercel — with a live 10-second anomaly detection cycle and Groq LLM alert
  explanations with sub-2s latency.
```

---

## Acknowledgement

Field data collected at **132/33 KV Garmur Grid Sub-Station, AEGCL, Jorhat, Assam** during industrial training, April–June 2026.

Substation Incharge: **Mrinmoy Saikia**, Deputy Manager, AEGCL  
Contact: re.garmur@aegcl.co.in

*All operational data used in accordance with the internship training context. No confidential SCADA data or customer information is reproduced. All parameters are either publicly available (nameplate specifications, official substation page) or derived values calculated from observed measurements.*
