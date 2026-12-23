
import pandas as pd
from oee import add_oee

df = pd.read_csv("production_data.csv")

df = add_oee(df)

row = df[
    (df["date"] == "2026-11-02") &
    (df["machine"] == "Press-1")
].iloc[0]

print("Availability:", row["availability"])
print("Performance:", row["performance"])
print("Quality:", row["quality"])
print("OEE:", row["oee"] * 100)
