import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest
from oee import add_oee

st.set_page_config(page_title="OEE Dashboard", layout="wide")
st.title("Production Monitoring and OEE Dashboard")

COLS = ["planned_min", "run_min", "ideal_cycle_sec", "total_parts", "rejected_parts"]
REQUIRED = set(COLS + ["date", "machine", "downtime_min", "downtime_reason"])

def kpi(d):
    ideal = (d["run_min"] * 60 / d["ideal_cycle_sec"]).sum()
    a = d["run_min"].sum() / d["planned_min"].sum()
    p = d["total_parts"].sum() / ideal
    q = (d["total_parts"].sum() - d["rejected_parts"].sum()) / d["total_parts"].sum()
    return pd.Series({"availability": a, "performance": p, "quality": q, "oee": a * p * q})

# ---- data (upload or default) ----
upload = st.sidebar.file_uploader("Upload production CSV", type="csv")
raw = pd.read_csv(upload) if upload else pd.read_csv("production_data.csv")
missing = REQUIRED - set(raw.columns)
if missing:
    st.error(f"CSV is missing columns: {', '.join(sorted(missing))}")
    st.stop()
if (raw["rejected_parts"] > raw["total_parts"]).any() or (raw[COLS] < 0).any().any():
    st.error("Invalid data: negative values, or rejects above total parts.")
    st.stop()
df = add_oee(raw)
df["date"] = pd.to_datetime(df["date"])
df["reject_rate"] = df["rejected_parts"] / df["total_parts"] * 100

# ---- sidebar filters ----
machines = st.sidebar.multiselect("Machines", sorted(df["machine"].unique()),
                                  default=sorted(df["machine"].unique()))
rng = st.sidebar.date_input("Date range", [df["date"].min(), df["date"].max()])
oee_limit = st.sidebar.slider("OEE alert limit (%)", 50, 90, 70)
rej_limit = st.sidebar.slider("Reject alert limit (%)", 1.0, 10.0, 4.0)
if len(rng) != 2:
    st.info("Pick both a start and an end date.")
    st.stop()
df = df[df["machine"].isin(machines) &
        (df["date"] >= pd.to_datetime(rng[0])) & (df["date"] <= pd.to_datetime(rng[1]))]
if df.empty:
    st.warning("No data for this selection.")
    st.stop()

# ---- KPI cards ----
k = kpi(df)
c = st.columns(5)
c[0].metric("OEE", f"{k['oee']*100:.1f}%")
c[1].metric("Availability", f"{k['availability']*100:.1f}%")
c[2].metric("Performance", f"{k['performance']*100:.1f}%")
c[3].metric("Quality", f"{k['quality']*100:.1f}%")
c[4].metric("Rejected parts", f"{int(df['rejected_parts'].sum()):,}")

# ---- alerts ----
by_m = df.groupby("machine")[COLS].apply(kpi)
rej_m = df.groupby("machine")[["rejected_parts", "total_parts"]].sum()
rej_m["rate"] = rej_m["rejected_parts"] / rej_m["total_parts"] * 100
st.subheader("Alerts")
alerts = [f"{m}: OEE {v*100:.1f}% is below the {oee_limit}% limit"
          for m, v in by_m["oee"].items() if v * 100 < oee_limit]
alerts += [f"{m}: reject rate {v:.1f}% is above the {rej_limit}% limit"
           for m, v in rej_m["rate"].items() if v > rej_limit]
if alerts:
    for a in alerts:
        st.warning(a)
else:
    st.success("All machines are within limits.")

# ---- charts ----
trend = df.groupby("date")[COLS].apply(kpi)["oee"].mul(100).reset_index()
fig_t = px.line(trend, x="date", y="oee", title="Daily OEE (%)")
fig_t.add_hline(y=oee_limit, line_dash="dash", annotation_text="limit")
st.plotly_chart(fig_t, use_container_width=True)

col1, col2 = st.columns(2)
dt = (df[df["downtime_reason"] != "None"].groupby("downtime_reason")["downtime_min"]
      .sum().sort_values(ascending=False).reset_index())
if not dt.empty:
    dt["cum"] = dt["downtime_min"].cumsum() / dt["downtime_min"].sum() * 100
    par = go.Figure()
    par.add_bar(x=dt["downtime_reason"], y=dt["downtime_min"], name="Minutes")
    par.add_scatter(x=dt["downtime_reason"], y=dt["cum"], name="Cumulative %", yaxis="y2")
    par.update_layout(title="Downtime Pareto",
                      yaxis2=dict(overlaying="y", side="right", range=[0, 105]))
    col1.plotly_chart(par, use_container_width=True)
col2.plotly_chart(px.bar(rej_m.reset_index(), x="machine", y="rate",
                         title="Reject rate (%) by machine"), use_container_width=True)

fig_m = px.bar(by_m["oee"].mul(100).reset_index(), x="machine", y="oee",
               title="OEE (%) by machine")
fig_m.add_hline(y=oee_limit, line_dash="dash")
st.plotly_chart(fig_m, use_container_width=True)

# ---- anomaly detection ----
st.subheader("Unusual days (anomaly detection)")
if len(df) >= 20:
    feats = df[["downtime_min", "oee", "reject_rate"]]
    df["flag"] = IsolationForest(contamination=0.03, random_state=42).fit_predict(feats)
    df["status"] = df["flag"].map({1: "Normal", -1: "Unusual"})
    st.plotly_chart(px.scatter(df, x="date", y="downtime_min", color="status",
                    color_discrete_map={"Normal": "#9aa5b1", "Unusual": "#e24b4a"},
                    title="Daily machine downtime - unusual shifts in red"),
                    use_container_width=True)
    st.dataframe(df[df["flag"] == -1][["date", "machine", "downtime_min",
                 "downtime_reason", "reject_rate", "oee"]], use_container_width=True)
else:
    st.info("Need at least 20 records for anomaly detection.")

with st.expander("View data"):
    st.dataframe(df, use_container_width=True)