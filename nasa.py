"""
nasa.py
Downloads NASA POWER daily precipitation for Owerri, April 2025 – March 2026.
Includes retry logic for transient SSL failures.
"""
import requests
import pandas as pd
import io
import time

url = "https://power.larc.nasa.gov/api/temporal/daily/point"
params = {
    "parameters": "PRECTOTCORR",
    "community": "AG",
    "longitude": 7.03,
    "latitude": 5.48,
    "start": "20250401",
    "end": "20260331",
    "format": "CSV"
}

response = None
for attempt in range(5):
    try:
        print(f"Attempt {attempt + 1}...")
        response = requests.get(url, params=params, timeout=180)
        response.raise_for_status()
        print("NASA POWER download successful.")
        break
    except Exception as e:
        print(f"Attempt {attempt + 1} failed: {e}")
        time.sleep(5)
        if attempt == 4:
            raise RuntimeError("NASA POWER download failed after 5 attempts.")

lines = response.text.splitlines()
start_idx = 0
for i, line in enumerate(lines):
    if line.startswith("YEAR") or line.startswith("DATE"):
        start_idx = i
        break

df_nasa = pd.read_csv(io.StringIO("\n".join(lines[start_idx:])))
df_nasa.columns = [c.strip() for c in df_nasa.columns]

if "YEAR" in df_nasa.columns and "DOY" in df_nasa.columns:
    df_nasa["date"] = pd.to_datetime(
        df_nasa["YEAR"].astype(str) + df_nasa["DOY"].astype(str).str.zfill(3),
        format="%Y%j"
    )

df_nasa.to_csv("nasa_power_owerri_2025_2026.csv", index=False)
print(df_nasa.head())
print(f"Rows: {len(df_nasa)}")