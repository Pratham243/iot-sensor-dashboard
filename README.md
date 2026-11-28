# Smart Semiconductor Logistics & Sample Center IoT Telemetry Platform

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask-black.svg)](https://flask.palletsprojects.com/)
[![Plotly](https://img.shields.io/badge/Visualization-Plotly%20Interactive-teal.svg)](https://plotly.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-grade IoT environmental telemetry and logistics monitoring platform designed for **semiconductor sample centers and automated cleanroom warehouses** (Industry 4.0).

Engineered to solve real-world material logistics challenges: continuous climatic condition monitoring of high-value silicon samples, automated statistical deviation detection (*Abweichungsidentifikation*), perpetual inventory reconciliation (*Permanente Lagerinventur*), and audit-compliant ERP/SAP data integration.

---

## 🌟 Key Functional Capabilities

### 1. Multi-Zone Sample Center Telemetry
- Simulates and monitors dedicated storage environments with strict tolerance thresholds:
  - **Zone-A (Cleanroom Wafer Storage):** Nominal 20.0°C – 22.5°C, 40% – 50% RH.
  - **Zone-B (Sample Racks & Lab Modules):** Nominal 19.0°C – 23.5°C, 35% – 55% RH.
  - **Zone-C (Cold-Chain Sensitive Transport Bins):** Nominal 2.0°C – 6.0°C, 30% – 45% RH.

### 2. Statistical Anomaly & Climatic Deviation Detection (*Abweichungen*)
- Implements real-time statistical process control ($\mu \pm 2\sigma$ control limits) to identify environmental excursions.
- Automatically flags temperature spikes and humidity threshold breaches with severity categorization (`TEMPERATURE_EXCURSION`, `HUMIDITY_SPIKE`).
- Visualizes excursions as high-contrast diamond anomaly markers on interactive Plotly time-series charts.

### 3. ERP & SAP ShapeLOG Logistics Reconciliation
- **Perpetual Inventory Validation (*Lagerinventur*):** Tracks batch-level sample records (`INF-WFR-xxxx`, `INF-SMP-xxxx`) with climatic compliance indicators.
- **Simulated SAP Sync Endpoint:** One-click `/api/sap/sync` reconciles pending excursion logs into resolved audit states.
- **Audit-Ready Data Export:** Generates standardized CSV reports with complete batch IDs, timestamps, and compliance flags for enterprise logistics reporting.

---

## 🏗️ System Architecture

```
[IoT Sensor Telemetry Nodes] ──> [SQLite / Time-Series Database]
                                        │
                                        ▼
                             [Flask Analytics Engine]
               ┌────────────────────────┼────────────────────────┐
               ▼                        ▼                        ▼
     [Statistical Anomaly      [Plotly Interactive      [SAP ERP ShapeLOG
          Detector]                 Dashboard]            Data Sync API]
```

---

## 💻 Tech Stack

- **Backend & Analytics:** Python 3.8+, Flask, Pandas, NumPy
- **Database:** SQLite3 with automated schema migrations and indexing
- **Data Visualization:** Plotly.js, Plotly Express, Plotly Graph Objects
- **Frontend:** Responsive HTML5/CSS3 with modern industrial engineering aesthetics
- **Integration:** RESTful JSON APIs, CSV Streaming Export, SAP ERP Reconciliation Hooks

---

## 🚀 Quick Start Guide

### 1. Clone the Repository
```bash
git clone https://github.com/Pratham243/iot-sensor-dashboard.git
cd iot-sensor-dashboard
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
*(Dependencies: `flask`, `pandas`, `plotly`)*

### 3. Initialize Logistics Telemetry Database
```bash
python database.py
```
*Generates historical multi-zone semiconductor sample records with controlled deviation distributions.*

### 4. Launch the Dashboard
```bash
python app.py
```
Open your browser at `http://127.0.0.1:5000` to interact with the live telemetry dashboard.

---

## 📡 API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Main interactive telemetry dashboard with filters and KPI stat cards. |
| `/api/data` | `GET` | Returns filtered JSON telemetry with statistical mean, deviation counts, and recent sample readings. |
| `/api/sap/sync` | `POST` | Simulates SAP S/4HANA ShapeLOG batch reconciliation for open deviations. |
| `/api/export/csv` | `GET` | Downloads audit-compliant CSV logistics report. |

---

## 👤 Author
**Prathamesh Shimpi**  
M.Sc. Artificial Intelligence @ BTU Cottbus-Senftenberg | Former M.Sc. Computer Science (Grade 1.2)  
[LinkedIn Profile](https://www.linkedin.com/in/prathamesh-shimpi0501/) | [GitHub Portfolio](https://github.com/Pratham243)
