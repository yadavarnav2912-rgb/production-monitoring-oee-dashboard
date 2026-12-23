import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# machine -> ideal cycle time in seconds per part
machines = {"Press-1": 30, "Press-2": 30, "Press-3": 45,
            "Weld-1": 60, "Weld-2": 60}
reasons = ["Breakdown", "Changeover", "No material", "Minor stoppage"]

rows = []
for date in pd.date_range("2026-11-01", periods=45):
    if date.weekday() == 6:          # skip Sundays
        continue
    for machine, ideal_ct in machines.items():
        planned = 480                # minutes per shift
        downtime = int(rng.choice([0, 15, 30, 45, 90],
                                  p=[.30, .30, .20, .15, .05]))
        if rng.random() < 0.02:      # rare bad day for anomaly detection
            downtime = int(rng.integers(150, 250))
        reason = rng.choice(reasons) if downtime else "None"
        run_time = planned - downtime
        performance = rng.uniform(0.80, 0.97)
        total = int(run_time * 60 / ideal_ct * performance)
        rejects = int(rng.binomial(total, rng.uniform(0.01, 0.05)))
        rows.append([date.date(), machine, planned, run_time, downtime,
                     reason, ideal_ct, total, rejects])

df = pd.DataFrame(rows, columns=[
    "date", "machine", "planned_min", "run_min", "downtime_min",
    "downtime_reason", "ideal_cycle_sec", "total_parts", "rejected_parts"])
df.to_csv("production_data.csv", index=False)
print(df.head(), len(df))