import requests
import pandas as pd
import io

# NASA POWER API parameters
url = "https://power.larc.nasa.gov/api/temporal/daily/point"
params = {
    "parameters": "PRECTOTCORR",      # Corrected precipitation, mm/day
    "community": "AG",                 # Agricultural community
    "longitude": 7.03,
    "latitude": 5.48,
    "start": "20190401",
    "end": "20200331",
    "format": "CSV"
}

response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

# Parse CSV response (NASA POWER CSV has header comments, need to skip)
lines = response.text.splitlines()
# Find actual data start line (usually after header line containing "YEAR")
start_idx = 0
for i, line in enumerate(lines):
    if line.startswith("YEAR") or line.startswith("DATE"):
        start_idx = i
        break

df_nasa = pd.read_csv(io.StringIO("\n".join(lines[start_idx:])))
df_nasa.columns = [c.strip() for c in df_nasa.columns]

# If YEAR and DOY columns exist, combine into date
if "YEAR" in df_nasa.columns and "DOY" in df_nasa.columns:
    df_nasa["date"] = pd.to_datetime(
        df_nasa["YEAR"].astype(str) + df_nasa["DOY"].astype(str).str.zfill(3),
        format="%Y%j"
    )

df_nasa.to_csv("nasa_power_owerri_2019_2020.csv", index=False)
print(df_nasa.head())
print(f"Rows: {len(df_nasa)}")