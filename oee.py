import pandas as pd

def add_oee(df):
    df = df.copy()
    df["availability"] = df["run_min"] / df["planned_min"]
    ideal_parts = df["run_min"] * 60 / df["ideal_cycle_sec"]
    df["performance"] = df["total_parts"] / ideal_parts
    df["quality"] = (df["total_parts"] - df["rejected_parts"]) / df["total_parts"]
    df["oee"] = df["availability"] * df["performance"] * df["quality"]
    return df