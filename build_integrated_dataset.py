"""
build_integrated_dataset.py
Aggregates 368-day daily weather into 6 bimonthly period blocks
and merges with insect abundance data.
"""
import pandas as pd
import numpy as np

# ------------------------------------------------------------------
# 1. Load data
# ------------------------------------------------------------------
weather = pd.read_csv("weather_daily.csv")
insects = pd.read_csv("insect_abundance.csv")

print(f"Weather rows: {len(weather)}")
print(f"Insect rows:  {len(insects)}")
print(f"Weather columns: {list(weather.columns)}")
print(f"Insect columns:  {list(insects.columns)}")

# ------------------------------------------------------------------
# 2. Detect the day column name (handles 'day' or 'day_index')
# ------------------------------------------------------------------
if "day_index" in weather.columns:
    day_col = "day_index"
elif "day" in weather.columns:
    day_col = "day"
else:
    raise ValueError(f"No day column found. Columns: {list(weather.columns)}")

print(f"Using day column: '{day_col}'")

# ------------------------------------------------------------------
# 3. Define period blocks based on day index structure
#    Wet season: days 1-215, Dry season: days 216-368
# ------------------------------------------------------------------
period_blocks = {
    1: ("Apr/May", 1, 61),
    2: ("Jun/Jul", 62, 122),
    3: ("Aug/Sep", 123, 183),
    4: ("Oct/Nov", 184, 214),
    5: ("Dec/Jan", 215, 275),
    6: ("Feb/Mar", 276, 368),
}

# ------------------------------------------------------------------
# 4. Aggregate weather per period
# ------------------------------------------------------------------
weather_agg = []
for pidx, (plabel, start_day, end_day) in period_blocks.items():
    block = weather[(weather[day_col] >= start_day) & (weather[day_col] <= end_day)]
    
    if len(block) == 0:
        print(f"WARNING: Period {pidx} ({plabel}) has no weather rows!")
        continue
    
    weather_agg.append({
        "period_index": pidx,
        "period_label": plabel,
        "day_start": start_day,
        "day_end": end_day,
        "days_in_block": len(block),
        "mean_temp_c": round(block["temp_c"].mean(), 3),
        "mean_humidity_pct": round(block["humidity_pct"].mean(), 3),
        "total_rainfall_mm": round(block["rainfall_mm"].sum(), 2),
        "rainy_days": int((block["rainfall_mm"] > 0).sum()),
        "max_daily_rainfall_mm": round(block["rainfall_mm"].max(), 2),
        "wet_day_fraction": round((block["season"] == "Wet").mean(), 3),
    })

weather_period = pd.DataFrame(weather_agg)
print("\n=== Weather Aggregated by Period ===")
print(weather_period.to_string(index=False))
weather_period.to_csv("weather_period_aggregated.csv", index=False)

# ------------------------------------------------------------------
# 5. Check insect data completeness
# ------------------------------------------------------------------
print("\n=== Insect Data Completeness Check ===")
n_species = insects["species"].nunique()
n_locations = insects["location"].nunique()
n_periods = insects["period"].nunique()
expected = n_species * n_locations * n_periods
print(f"Species: {n_species}, Locations: {n_locations}, Periods: {n_periods}")
print(f"Expected rows (if full grid): {expected}")
print(f"Actual rows: {len(insects)}")
if len(insects) < expected:
    print(f"Missing rows: {expected - len(insects)}")
    combo = insects.groupby(["species", "location"]).size().reset_index(name="n_periods")
    incomplete = combo[combo["n_periods"] < n_periods]
    if len(incomplete) > 0:
        print("\nIncomplete species-location combinations:")
        print(incomplete.to_string(index=False))
else:
    print("Full grid present.")

# ------------------------------------------------------------------
# 6. Merge with insect data
# ------------------------------------------------------------------
insects["period"] = insects["period"].str.strip()

integrated = insects.merge(
    weather_period,
    left_on="period",
    right_on="period_label",
    how="left"
)

integrated = integrated.drop(columns=["period_label"])

unmatched = integrated[integrated["period_index"].isna()]
if len(unmatched) > 0:
    print(f"\nWARNING: {len(unmatched)} rows did not match a period!")
    print(unmatched["period"].unique())
else:
    print("\nAll insect rows matched a weather period.")

integrated.to_csv("integrated_insect_weather.csv", index=False)
print(f"\nIntegrated rows: {len(integrated)}")
print(f"Integrated columns: {list(integrated.columns)}")
print("\nFirst 5 rows:")
print(integrated.head().to_string(index=False))

# ------------------------------------------------------------------
# 7. Verify no missing values in weather columns
# ------------------------------------------------------------------
weather_cols = ["mean_temp_c", "mean_humidity_pct", "total_rainfall_mm",
                "rainy_days", "max_daily_rainfall_mm", "wet_day_fraction"]
missing = integrated[weather_cols].isna().sum()
print("\nMissing values in weather columns:")
print(missing)