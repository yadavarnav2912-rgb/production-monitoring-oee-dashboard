# Production Monitoring and OEE Dashboard

**Internship Project — Nagata India Pvt. Ltd.**

Prototype built using simulated manufacturing production data.

## Features
- OEE calculation (Availability, Performance and Quality)
- Machine and date filters
- Downtime Pareto analysis
- Rejection analysis
- Performance threshold alerts
- Isolation Forest anomaly detection
- CSV upload

## Run Locally
```bash
pip install -r requirements.txt
python generate_data.py
streamlit run app.py
```

## CSV Columns
`date`, `machine`, `planned_min`, `run_min`, `downtime_min`, `downtime_reason`, `ideal_cycle_sec`, `total_parts`, `rejected_parts`

## Live Demo
[Open Dashboard](https://oee-dashboard-arnav.streamlit.app/)

**Note:** Uses simulated data; not connected to live factory systems.
