"""Step 2: Run full analytics pipeline & save charts + CSV results in /output.
Run:  python analysis.py
"""
import os, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from utils import *

os.makedirs("output", exist_ok=True)
df = add_pollution_index(load_and_clean())
print(f"Records processed: {len(df):,}\n")

# 1) Station ranking
rank = df.groupby("station").agg(avg_mpi=("mpi", "mean"), avg_oil=("oil_ppm", "mean"),
        avg_plastic=("microplastic_per_m3", "mean"), avg_ph=("ph", "mean")).round(2) \
        .sort_values("avg_mpi", ascending=False)
rank.to_csv("output/station_ranking.csv")
print("=== Station ranking (most polluted first) ===\n", rank, "\n")

# 2) Yearly comparison
yearly = df.groupby("year")[["mpi", "oil_ppm", "microplastic_per_m3", "ph", "dissolved_oxygen_mgl"]].mean().round(2)
yearly.to_csv("output/yearly_summary.csv")
print("=== Yearly comparison ===\n", yearly, "\n")

# 3) Trend + forecast
m = monthly_trend(df)
slope, _ = trend_slope(m)
fc = forecast(m, 6)
print(f"=== Trend === Overall MPI is changing by {slope:+.3f} per month "
      f"({'WORSENING' if slope > 0 else 'IMPROVING'})\n")

# 4) Anomalies
an = detect_anomalies(df)
an[["timestamp", "station", "oil_ppm", "microplastic_per_m3"]].to_csv("output/pollution_events.csv", index=False)
print(f"=== Pollution events detected (z-score > 3): {len(an):,} ===")
print(an[["timestamp", "station", "oil_ppm", "microplastic_per_m3"]].head(5).to_string(index=False), "\n")

# 5) Risk distribution
print("=== Risk distribution (%) ===\n", (df.risk.value_counts(normalize=True) * 100).round(1))

# ---- Charts ----
plt.figure(figsize=(9, 4)); plt.plot(m.month, m.mpi, label="Actual MPI")
plt.plot(fc.month, fc.mpi, "r--", label="6-month forecast")
plt.title("Marine Pollution Index - Trend & Forecast"); plt.legend(); plt.grid(alpha=.3)
plt.tight_layout(); plt.savefig("output/trend_forecast.png", dpi=120); plt.close()

rank.avg_mpi.sort_values().plot(kind="barh", color="teal", figsize=(8, 5), title="Average MPI by Station")
plt.tight_layout(); plt.savefig("output/station_ranking.png", dpi=120); plt.close()

pivot = df.assign(mon=df.timestamp.dt.month).pivot_table(index="station", columns="mon", values="mpi")
plt.figure(figsize=(9, 5)); plt.imshow(pivot, aspect="auto", cmap="YlOrRd")
plt.xticks(range(12), range(1, 13)); plt.yticks(range(len(pivot)), pivot.index)
plt.colorbar(label="MPI"); plt.title("Seasonal Heatmap (Station x Month)"); plt.xlabel("Month")
plt.tight_layout(); plt.savefig("output/seasonal_heatmap.png", dpi=120); plt.close()
print("\nCharts + CSVs saved in /output")
