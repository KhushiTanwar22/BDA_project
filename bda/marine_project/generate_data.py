"""Step 1: Generate a realistic synthetic marine sensor dataset (IoT-style big data).
Run:  python generate_data.py
Output: data/marine_data.csv  (~175,000 rows)
"""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)

# station, lat, lon, pollution_level (higher = more polluted coast)
STATIONS = [
    ("Mumbai",        18.95, 72.83, 1.6),
    ("Kandla",        23.03, 70.22, 1.5),
    ("Chennai",       13.08, 80.29, 1.4),
    ("Kolkata-Digha", 21.62, 87.55, 1.3),
    ("Visakhapatnam", 17.69, 83.30, 1.2),
    ("Kochi",          9.97, 76.27, 1.1),
    ("Mangalore",     12.91, 74.85, 1.0),
    ("Paradip",       20.32, 86.61, 1.0),
    ("Goa",           15.50, 73.83, 0.7),
    ("Andaman",       11.62, 92.73, 0.5),
]

hours = pd.date_range("2023-01-01", "2024-12-31 23:00", freq="h")
frames = []
for i, (name, lat, lon, lvl) in enumerate(STATIONS, 1):
    n = len(hours)
    t = np.arange(n) / n                       # 0..1 progress -> long-term trend
    month = hours.month.values
    monsoon = np.isin(month, [6, 7, 8, 9]).astype(float)   # runoff season
    trend = 1 + 0.35 * t * lvl                  # pollution slowly increasing

    df = pd.DataFrame({
        "timestamp": hours,
        "station_id": f"ST{i:02d}",
        "station": name, "lat": lat, "lon": lon,
        "temperature_c": 27 + 3*np.sin(2*np.pi*(hours.dayofyear.values-90)/365) + rng.normal(0, 0.6, n),
        "ph": 8.1 - 0.25*t*lvl + rng.normal(0, 0.06, n),                        # acidification
        "dissolved_oxygen_mgl": 6.8 - 1.0*t*lvl - 0.4*monsoon + rng.normal(0, 0.3, n),
        "turbidity_ntu": (3.0*lvl*(1 + 0.8*monsoon)) * trend + rng.normal(0, 0.5, n),
        "nitrate_mgl": (3.5*lvl*(1 + 0.5*monsoon)) * trend + rng.normal(0, 0.5, n),
        "oil_ppm": np.abs((1.2*lvl) * trend + rng.normal(0, 0.3, n)),
        "microplastic_per_m3": np.abs((30*lvl*(1 + 0.6*monsoon)) * trend + rng.normal(0, 6, n)),
        "lead_ppb": np.abs((3.0*lvl) * trend + rng.normal(0, 0.7, n)),
    })
    # random pollution events (oil spills / dumping) = anomalies
    spikes = rng.random(n) < 0.002
    df.loc[spikes, "oil_ppm"] *= rng.uniform(4, 9, spikes.sum())
    df.loc[spikes, "microplastic_per_m3"] *= rng.uniform(2, 4, spikes.sum())
    # sensor faults -> missing values (needs cleaning)
    for col in ["ph", "turbidity_ntu", "oil_ppm", "lead_ppb"]:
        df.loc[rng.random(n) < 0.01, col] = np.nan
    frames.append(df)

data = pd.concat(frames, ignore_index=True)
num = data.select_dtypes("number").columns
data[num] = data[num].round(3)
data.to_csv("data/marine_data.csv", index=False)
print(f"Dataset created: {len(data):,} rows x {data.shape[1]} columns -> data/marine_data.csv")
