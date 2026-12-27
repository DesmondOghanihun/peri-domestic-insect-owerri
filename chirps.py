import os
import time
import pandas as pd
import rasterio
from rasterio.windows import Window
from rasterio.transform import rowcol

# Reduce unnecessary requests to CHC server
os.environ["GDAL_DISABLE_READDIR_ON_OPEN"] = "EMPTY_DIR"
os.environ["CPL_VSIL_CURL_ALLOWED_EXTENSIONS"] = ".tif,.cog"

lat, lon = 5.48, 7.03
dates = pd.date_range(start="2019-04-01", end="2020-03-31", freq="D")
records = []

for dt in dates:
    # CHIRPS v3.0 final/rnl COG path (correct path per CHC)
    url = (
        f"https://data.chc.ucsb.edu/products/CHIRPS/v3.0/daily/final/rnl/cogs/"
        f"{dt.year}/chirps-v3.0.rnl.{dt.strftime('%Y.%m.%d')}.cog"
    )
    
    for attempt in range(3):
        try:
            with rasterio.open(url) as src:
                row, col = rowcol(src.transform, lon, lat)
                val = src.read(1, window=Window(col, row, 1, 1))[0, 0]
                rainfall = None if val == -9999 else float(val)
                records.append({"date": dt.strftime("%Y-%m-%d"), "rainfall_mm": rainfall})
                print(f"{dt.strftime('%Y-%m-%d')}: {rainfall} mm")
            break
        except Exception as e:
            print(f"Retrying {dt.strftime('%Y-%m-%d')} (attempt {attempt + 1})...")
            time.sleep(3)
            if attempt == 2:
                records.append({"date": dt.strftime("%Y-%m-%d"), "rainfall_mm": None})
                print(f"Failed {dt.strftime('%Y-%m-%d')}: {e}")
    
    # Comply with CHC fair use limit: ~1 request per second
    time.sleep(1)

df_chirps = pd.DataFrame(records)
df_chirps.to_csv("chirps_owerri_2019_2020.csv", index=False)
print(df_chirps.head())
print(f"Rows: {len(df_chirps)}")