import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_autorefresh import st_autorefresh

API = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
st.set_page_config(page_title="Predictive Maintenance", page_icon="⚙️", layout="wide")
st_autorefresh(interval=3000, key="refresh")
st.title("⚙️ Predictive Maintenance Control Center")
st.caption("Live industrial equipment monitoring · 24-hour failure-risk estimates")

def get(path):
    try:
        r = requests.get(API+path, timeout=3)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None

m = get("/api/metrics")
latest = get("/api/sensors/latest")
alerts = get("/api/alerts?limit=30")
history = get("/api/sensors/history?limit=300")
if m is None:
    st.error("API unavailable. Check Docker services and API logs.")
    st.stop()

a,b,c,d = st.columns(4)
a.metric("Sensor readings", f"{m['total_readings']:,}")
b.metric("Alerts generated", m["total_alerts"])
c.metric("Latest failure probability", f"{(m['latest_failure_probability'] or 0):.1%}")
d.metric("Machines monitored", len(latest or []))
st.divider()
left,right = st.columns([1.4,1])
with left:
    st.subheader("Equipment health")
    if latest:
        for row in latest:
            risk = float(row["failure_probability"])
            state = "🔴 HIGH RISK" if risk >= .70 else ("🟠 WATCH" if risk >= .40 else "🟢 NORMAL")
            st.markdown(f"**{row['machine_id']}** · {state}")
            st.progress(min(max(risk,0),1), text=f"Failure probability: {risk:.1%}")
            st.caption(f"Temp {row.get('temperature_c')} °C · Vibration {row.get('vibration_mms')} mm/s · Pressure {row.get('pressure_bar')} bar · RPM {row.get('rpm')} · Current {row.get('current_a')} A")
            if row.get("drift_flag"): st.warning("Possible sensor drift detected.")
            if row.get("quality_flags"): st.caption("Data quality: "+", ".join(row["quality_flags"]))
    else:
        st.info("Waiting for sensor data.")
with right:
    st.subheader("Recent alerts")
    if alerts:
        for alert in alerts[:8]:
            st.error(f"**{alert['machine_id']}** · {alert['failure_probability']:.1%}\n\n{alert['message']}")
    else:
        st.success("No alerts recorded yet.")
st.divider()
st.subheader("Sensor and risk trends")
if history:
    df = pd.DataFrame(history)
    df["recorded_at"] = pd.to_datetime(df["recorded_at"], errors="coerce")
    machines = sorted(df["machine_id"].dropna().unique().tolist())
    machine = st.selectbox("Machine", machines)
    view = df[df.machine_id == machine].sort_values("recorded_at")
    x,y = st.columns(2)
    with x:
        feature = st.selectbox("Sensor metric", ["temperature_c","vibration_mms","pressure_bar","rpm","current_a"])
        st.plotly_chart(px.line(view, x="recorded_at", y=feature, title=feature.replace("_"," ").title()), use_container_width=True)
    with y:
        fig = px.area(view, x="recorded_at", y="failure_probability", title="Predicted failure probability", range_y=[0,1])
        fig.add_hline(y=.70, line_dash="dash", annotation_text="Alert threshold 70%")
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Charts appear when readings arrive.")
with st.expander("Model and data limitations"):
    st.write("The included classifier is trained on generated synthetic sensor history and illustrative labels. Its scores are not evidence of real industrial predictive accuracy. Replace this data with timestamped equipment readings and verified failure events before operational use.")
    st.write("API documentation:", API+"/docs")
