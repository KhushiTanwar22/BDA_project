"""Core analytics functions (used by analysis.py, spark_job.py and dashboard.py)."""
import numpy as np, pandas as pd

# Safe limits used to normalise each pollutant (value / limit = 1.0 means "at limit")
LIMITS = {"oil_ppm": 3.0, "microplastic_per_m3": 60.0, "lead_ppb": 6.0,
          "nitrate_mgl": 6.0, "turbidity_ntu": 6.0}
POLLUTANTS = list(LIMITS)


def load_and_clean(path="data/marine_data.csv"):
    df = pd.read_csv(path, parse_dates=["timestamp"])
    # fill missing sensor values with the station's median (data cleaning step)
    for c in df.columns[df.isna().any()]:
        df[c] = df.groupby("station")[c].transform(lambda s: s.fillna(s.median()))
    df["year"] = df.timestamp.dt.year
    df["month"] = df.timestamp.dt.to_period("M").dt.to_timestamp()
    return df


def add_pollution_index(df):
    """Marine Pollution Index (MPI, 0-100+). Higher = worse."""
    parts = [(df[c] / LIMITS[c]).clip(upper=3) for c in POLLUTANTS]
    parts.append(((8.1 - df["ph"]).clip(lower=0) / 0.6).clip(upper=3))            # acidification
    parts.append(((6.0 - df["dissolved_oxygen_mgl"]).clip(lower=0) / 3).clip(upper=3))  # low oxygen
    df = df.copy()
    df["mpi"] = (sum(parts) / len(parts) * 50).round(2)
    df["risk"] = pd.cut(df["mpi"], [-1, 35, 50, 65, 1000],
                        labels=["Low", "Moderate", "High", "Critical"])
    return df


def monthly_trend(df, station=None):
    d = df if station in (None, "All") else df[df.station == station]
    return d.groupby("month")["mpi"].mean().reset_index()


def trend_slope(monthly):
    """Linear regression slope: change in MPI per month."""
    x = np.arange(len(monthly))
    slope, intercept = np.polyfit(x, monthly["mpi"].values, 1)
    return slope, intercept


def forecast(monthly, months=6):
    slope, intercept = trend_slope(monthly)
    n = len(monthly)
    future_idx = pd.date_range(monthly["month"].iloc[-1], periods=months + 1, freq="MS")[1:]
    vals = [intercept + slope * (n + i) for i in range(months)]
    return pd.DataFrame({"month": future_idx, "mpi": vals})


def detect_anomalies(df, z=3.0):
    """Z-score anomaly detection per station on oil + microplastics (pollution events)."""
    d = df.copy()
    for c in ["oil_ppm", "microplastic_per_m3"]:
        g = d.groupby("station")[c]
        d[c + "_z"] = (d[c] - g.transform("mean")) / g.transform("std")
    mask = (d["oil_ppm_z"] > z) | (d["microplastic_per_m3_z"] > z)
    return d[mask].sort_values("oil_ppm_z", ascending=False)
