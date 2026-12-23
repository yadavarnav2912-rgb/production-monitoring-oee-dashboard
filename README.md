# Production Monitoring and OEE Dashboard
Internship project at Nagata India Pvt. Ltd. Prototype built on simulated data.

## Features
OEE (availability, performance, quality), machine and date filters, downtime Pareto,
reject analysis, limit alerts, Isolation Forest anomaly flag, CSV upload.

## Run
pip install -r requirements.txt
python generate_data.py
streamlit run app.py

## CSV columns
date, machine, planned_min, run_min, downtime_min, downtime_reason,
ideal_cycle_sec, total_parts, rejected_parts

## Live demo
[Streamlit link]