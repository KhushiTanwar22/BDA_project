"""Step 3: Interactive dashboard (show this to teacher).
Run:  streamlit run dashboard.py
"""
import pandas as pd, streamlit as st
from utils import *

st.set_page_config(page_title="Marine Pollution Monitor", page_icon="🌊", layout="wide")

@st.cache_data
def get_data():
    return add_pollution_index(load_and_clean())

df = get_data()
st.title("🌊 Marine Pollution Monitoring & Trend Analysis")
st.caption("Big Data Analytics Mini Project | 175K+ sensor records from 10 coastal stations")

# ---- Sidebar filters ----
st.sidebar.header("Filters")
stations = st.sidebar.multiselect("Stations", sorted(df.station.unique()), default=sorted(df.station.unique()))
years = st.sidebar.multiselect("Year", sorted(df.year.unique()), default=sorted(df.year.unique()))
f = df[df.station.isin(stations) & df.year.isin(years)]
if f.empty:
    st.warning("Select at least one station and year."); st.stop()

# ---- KPIs ----
m = monthly_trend(f); slope, _ = trend_slope(m) if len(m) > 1 else (0, 0)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Records", f"{len(f):,}")
c2.metric("Avg Pollution Index", f"{f.mpi.mean():.1f}")
c3.metric("Trend", "Worsening" if slope > 0 else "Improving", f"{slope:+.2f} per month", delta_color="inverse")
c4.metric("Critical readings", f"{(f.risk == 'Critical').sum():,}")

tab1, tab2, tab3, tab4 = st.tabs(["📈 Trend & Forecast", "📍 Stations & Map", "🚨 Pollution Events", "🧪 Pollutants"])

with tab1:
    fc = forecast(m, 6) if len(m) > 1 else pd.DataFrame(columns=["month", "mpi"])
    chart = pd.concat([m.set_index("month").rename(columns={"mpi": "Actual"}),
                       fc.set_index("month").rename(columns={"mpi": "Forecast"})], axis=1)
    st.subheader("Monthly Pollution Index with 6-month forecast")
    st.line_chart(chart)
    st.subheader("Seasonal pattern (monsoon runoff raises pollution)")
    st.bar_chart(f.assign(mon=f.timestamp.dt.month).groupby("mon").mpi.mean())

with tab2:
    st.subheader("Station ranking")
    rank = f.groupby("station").agg(lat=("lat", "first"), lon=("lon", "first"),
            avg_mpi=("mpi", "mean")).sort_values("avg_mpi", ascending=False)
    a, b = st.columns([1, 1])
    a.bar_chart(rank.avg_mpi)
    b.map(rank.assign(size=rank.avg_mpi * 4000).reset_index(), latitude="lat", longitude="lon", size="size")
    st.dataframe(rank.round(2))

with tab3:
    z = st.slider("Sensitivity (z-score threshold)", 2.0, 6.0, 3.0, 0.5)
    an = detect_anomalies(f, z)
    st.subheader(f"{len(an):,} pollution events detected (oil spill / plastic dumping)")
    st.dataframe(an[["timestamp", "station", "oil_ppm", "microplastic_per_m3", "mpi"]].head(200))
    st.line_chart(an.groupby("month").size())

with tab4:
    pol = st.selectbox("Pollutant", ["oil_ppm", "microplastic_per_m3", "lead_ppb", "nitrate_mgl",
                                     "turbidity_ntu", "ph", "dissolved_oxygen_mgl"])
    st.line_chart(f.groupby(["month", "station"])[pol].mean().unstack())
    st.subheader("Risk level distribution")
    st.bar_chart(f.risk.value_counts())

st.download_button("⬇ Download filtered data (CSV)", f.to_csv(index=False), "filtered_marine_data.csv")
