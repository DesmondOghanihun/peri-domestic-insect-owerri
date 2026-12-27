import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr

# Load the three rainfall sequences
station = pd.read_csv("weather_daily.csv")
nasa = pd.read_csv("nasa_power_owerri_2019_2020.csv")
chirps = pd.read_csv("chirps_owerri_2019_2020.csv")

# Extract rainfall values
station_rain = station["rainfall_mm"].values.astype(float)
nasa_rain = nasa["PRECTOTCORR"].values.astype(float)
chirps_rain = chirps["rainfall_mm"].values.astype(float)

print(f"Station: {len(station_rain)} days")
print(f"NASA POWER: {len(nasa_rain)} days")
print(f"CHIRPS: {len(chirps_rain)} days")

# Basic statistics comparison
print("\n--- Rainfall Statistics (mm/day) ---")
for name, arr in [("Station (368d)", station_rain),
                  ("NASA POWER (366d)", nasa_rain),
                  ("CHIRPS (366d)", chirps_rain)]:
    print(f"{name}: mean={np.nanmean(arr):.2f}, "
          f"max={np.nanmax(arr):.1f}, "
          f"rainy_days(>0)={(arr > 0).sum()}")

# Sliding window alignment
# Station sequence has 368 days; NASA/CHIRPS have 366 days.
# We shift the station sequence within the reference sequence.
# offset > 0 means station day 1 corresponds to reference day (offset+1)
def sliding_align(station_seq, ref_seq, max_offset=30):
    results = []
    n_station = len(station_seq)
    n_ref = len(ref_seq)
    
    for offset in range(-max_offset, max_offset + 1):
        # Determine overlapping indices
        if offset >= 0:
            # station starts at ref index offset
            s_start = 0
            r_start = offset
            length = min(n_station, n_ref - offset)
        else:
            # ref starts at station index -offset
            s_start = -offset
            r_start = 0
            length = min(n_station + offset, n_ref)
        
        if length < 100:
            continue
        
        a = station_seq[s_start:s_start + length]
        b = ref_seq[r_start:r_start + length]
        
        # Remove NaN pairs
        mask = ~(np.isnan(a) | np.isnan(b))
        a, b = a[mask], b[mask]
        
        if len(a) < 100:
            continue
        
        r_p, p_p = pearsonr(a, b)
        r_s, p_s = spearmanr(a, b)
        results.append({
            "offset": offset,
            "overlap_days": length,
            "pearson_r": r_p,
            "pearson_p": p_p,
            "spearman_r": r_s,
            "spearman_p": p_s,
        })
    
    df = pd.DataFrame(results)
    return df

# Run alignment
df_nasa = sliding_align(station_rain, nasa_rain)
df_chirps = sliding_align(station_rain, chirps_rain)

print("\n=== NASA POWER Alignment ===")
print(df_nasa.sort_values("pearson_r", ascending=False).head(10).to_string(index=False))

print("\n=== CHIRPS Alignment ===")
print(df_chirps.sort_values("pearson_r", ascending=False).head(10).to_string(index=False))

# Save full alignment results
df_nasa.to_csv("alignment_nasa.csv", index=False)
df_chirps.to_csv("alignment_chirps.csv", index=False)

# Extract best offset
best_nasa = df_nasa.loc[df_nasa["pearson_r"].idxmax()]
best_chirps = df_chirps.loc[df_chirps["pearson_r"].idxmax()]

print("\n=== Best Alignment Summary ===")
print(f"NASA POWER: offset={int(best_nasa['offset'])} days, "
      f"Pearson r={best_nasa['pearson_r']:.3f}, "
      f"Spearman r={best_nasa['spearman_r']:.3f}")
print(f"CHIRPS:     offset={int(best_chirps['offset'])} days, "
      f"Pearson r={best_chirps['pearson_r']:.3f}, "
      f"Spearman r={best_chirps['spearman_r']:.3f}")

# Decision rule
print("\n=== Decision ===")
if (best_nasa["pearson_r"] > 0.3 and
    best_chirps["pearson_r"] > 0.3 and
    abs(best_nasa["offset"] - best_chirps["offset"]) <= 7):
    offset_days = int(round((best_nasa["offset"] + best_chirps["offset"]) / 2))
    inferred_start = pd.Timestamp("2019-04-01") + pd.Timedelta(days=offset_days)
    print(f"Both sources agree (offset ~{offset_days} days).")
    print(f"Inferred station Day 1 ≈ {inferred_start.strftime('%Y-%m-%d')}")
    print("Use this date for temporal alignment.")
else:
    print("Alignment unreliable or inconsistent between sources.")
    print("Recommendation: use period_index (1-6) as temporal variable.")
    print("Alternatively, request daily data from NiMet for confirmation.")