# 🌊 Marine Pollution Monitoring & Trend Analysis
**Big Data Analytics Mini Project**

## 1. Problem Statement
Oceans receive oil, plastics, heavy metals and nutrient runoff. Coastal sensors generate huge
continuous data (hourly readings x many stations). This project processes that data to
**monitor pollution, find trends, detect pollution events and forecast future levels**.

## 2. Objectives
1. Ingest and clean large marine sensor data (175K+ records).
2. Compute a **Marine Pollution Index (MPI)** and risk level (Low/Moderate/High/Critical).
3. Analyse **trends** (yearly, monthly, seasonal) and rank stations.
4. Detect **anomalies** (oil spills / plastic dumping) using z-score.
5. **Forecast** next 6 months using linear regression.
6. Present everything in an interactive dashboard.

## 3. Architecture (Pipeline)
```
Sensors (10 stations, hourly)  ->  CSV data lake (data/)
   -> Cleaning (missing values -> station median)
   -> Processing (Pandas / Apache Spark: groupBy, SQL)
   -> Analytics (MPI, trend, regression forecast, anomaly detection)
   -> Visualisation (Streamlit dashboard + PNG charts)
```

## 4. Parameters (Features)
temperature, pH, dissolved oxygen, turbidity, nitrate, oil (ppm), microplastics (per m3), lead (ppb)

## 5. Marine Pollution Index (MPI)
Each pollutant is divided by its safe limit (capped at 3x); pH drop below 8.1 (ocean acidification)
and low dissolved oxygen add penalty terms. MPI = average of all terms x 50.
Risk: <35 Low, 35-50 Moderate, 50-65 High, >65 Critical.

## 6. How to Run (Laptop)
Install Python 3.9+ from python.org (tick "Add to PATH"). Open terminal in this folder:
```
pip install -r requirements.txt
python generate_data.py        # creates dataset
python analysis.py             # console results + charts in /output
streamlit run dashboard.py     # opens dashboard in browser (http://localhost:8501)
```
Shortcut: double-click `run_all.bat` (Windows) or run `bash run_all.sh` (Mac/Linux).

**Optional Spark:** `pip install pyspark` (Java required) then `python spark_job.py`.

## 7. Demo Flow (5 minutes)
1. Show problem + architecture slide/diagram.
2. Run `python analysis.py` -> show ranking, yearly comparison, "WORSENING" trend.
3. Run dashboard -> filter stations/years, show forecast, map, pollution events, seasonal pattern.
4. (Optional) Run `spark_job.py` to show big data framework.
5. Conclusion.

## 8. Results (sample output)
- Most polluted: Mumbai, Kandla, Chennai; cleanest: Andaman, Goa.
- Avg MPI rose from ~26 (2023) to ~33 (2024); trend ~ +0.64 per month.
- Monsoon months show higher pollution (runoff); ~360 pollution events detected.

## 9. Viva Questions & Answers
**Why is this Big Data?** Volume (175K+ rows, scalable to millions), Velocity (hourly streaming sensors),
Variety (multiple parameters/sensors), Veracity (missing/noisy values cleaned).
**Why Spark?** Distributed in-memory processing, scales on clusters; same code works from laptop to cluster.
**How are anomalies detected?** z-score = (x - mean)/std per station; z > 3 means rare extreme event.
**How is forecasting done?** Linear regression on monthly MPI (numpy polyfit); slope = change per month.
**How did you handle missing values?** Filled with station-wise median (sensor faults ~1%).
**Is the data real?** Synthetic but modelled on real behaviour (monsoon runoff, rising trend,
acidification). Can be replaced with real data (CPCB / INCOIS / NOAA) by keeping the same column names.
**Limitations?** Linear forecast is simple; future work: ARIMA/LSTM, real-time Kafka streaming, satellite data.
**Future scope:** IoT live feed, Kafka + Spark Streaming, ML prediction, alerts via SMS.

## 10. Conclusion
The system turns raw marine sensor data into actionable insight: it ranks polluted regions,
shows pollution is increasing, detects spill events and forecasts future risk.
