"""
align_weather.py
Sliding-window alignment of 368-day station rainfall with NASA POWER and CHIRPS
for the 2025–2026 period.
"""
import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr

station = pd.read_csv("weather_daily.csv")
nasa = pd.read_csv("nasa_power_owerri_2025_2026.csv")      # CHANGED
chirps = pd.read_csv("chirps_owerri_2025_2026.csv")         # CHANGED

station_rain = station["rainfall_mm"].values.astype(float)
nasa_rain = nasa["PRECTOTCORR"].values.astype(float)
chirps_rain = chirps["rainfall_mm"].values.astype(float)

print(f"Station: {len(station_rain)} days")
print(f"NASA POWER: {len(nasa_rain)} days")
print(f"CHIRPS: {len(chirps_rain)} days")

def sliding_align(station_seq, ref_seq, max_offset=30):
    results = []
    n_station = len(station_seq)
    n_ref = len(ref_seq)
    for offset in range(-max_offset, max_offset + 1):
        if offset >= 0:
            s_start, r_start = 0, offset
            length = min(n_station, n_ref - offset)
        else:
            s_start, r_start = -offset, 0
            length = min(n_station + offset, n_ref)
        if length < 100:
            continue
        a = station_seq[s_start:s_start + length]
        b = ref_seq[r_start:r_start + length]
        mask = ~(np.isnan(a) | np.isnan(b))
        a, b = a[mask], b[mask]
        if len(a) < 100:
            continue
        r_p, p_p = pearsonr(a, b)
        r_s, p_s = spearmanr(a, b)
        results.append({
            "offset": offset, "overlap_days": length,
            "pearson_r": r_p, "pearson_p": p_p,
            "spearman_r": r_s, "spearman_p": p_s,
        })
    return pd.DataFrame(results)

df_nasa = sliding_align(station_rain, nasa_rain)
df_chirps = sliding_align(station_rain, chirps_rain)

df_nasa.to_csv("alignment_nasa_2025_2026.csv", index=False)
df_chirps.to_csv("alignment_chirps_2025_2026.csv", index=False)

best_nasa = df_nasa.loc[df_nasa["pearson_r"].idxmax()]
best_chirps = df_chirps.loc[df_chirps["pearson_r"].idxmax()]

print("\n=== Best Alignment Summary ===")
print(f"NASA POWER: offset={int(best_nasa['offset'])} days, Pearson r={best_nasa['pearson_r']:.3f}")
print(f"CHIRPS:     offset={int(best_chirps['offset'])} days, Pearson r={best_chirps['pearson_r']:.3f}")

if (best_nasa["pearson_r"] > 0.3 and
    best_chirps["pearson_r"] > 0.3 and
    abs(best_nasa["offset"] - best_chirps["offset"]) <= 7):
    offset_days = int(round((best_nasa["offset"] + best_chirps["offset"]) / 2))
    inferred_start = pd.Timestamp("2025-04-01") + pd.Timedelta(days=offset_days)  # CHANGED
    print(f"\nBoth sources agree (offset ~{offset_days} days).")
    print(f"Inferred station Day 1 ≈ {inferred_start.strftime('%Y-%m-%d')}")
else:
    print("\nAlignment unreliable or inconsistent between sources.")
    print("Recommendation: use period_index (1-6) as temporal variable.")