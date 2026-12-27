"""
explore_integrated.py
Exploratory analysis of integrated insect-weather dataset.
"""
import pandas as pd
import numpy as np

df = pd.read_csv("integrated_insect_weather.csv")

print(f"Rows: {len(df)}")
print(f"Columns: {list(df.columns)}")

period_order = ["Apr/May", "Jun/Jul", "Aug/Sep", "Oct/Nov", "Dec/Jan", "Feb/Mar"]
period_order = [p for p in period_order if p in df["period"].unique()]

# ------------------------------------------------------------------
# 1. Period-level weather summary
# ------------------------------------------------------------------
print("\n=== Weather by Period ===")
weather_cols = ["period_index", "period", "mean_temp_c", "mean_humidity_pct",
                "total_rainfall_mm", "rainy_days", "wet_day_fraction"]
print(df[weather_cols].drop_duplicates().sort_values("period_index").to_string(index=False))

# ------------------------------------------------------------------
# 2. Total abundance by period (sum of species-location means)
# ------------------------------------------------------------------
print("\n=== Total Mean Abundance by Period ===")
by_period = df.groupby("period")["mean"].sum().reindex(period_order)
print(by_period)

# ------------------------------------------------------------------
# 3. Species x Period matrix (for heatmap)
# ------------------------------------------------------------------
pivot_species = df.pivot_table(
    values="mean",
    index="species",
    columns="period",
    aggfunc="sum"
)
pivot_species = pivot_species.reindex(columns=period_order)
print("\n=== Species x Period Matrix ===")
print(pivot_species.to_string())
pivot_species.to_csv("species_period_matrix.csv")

# ------------------------------------------------------------------
# 4. Location x Species matrix (for heatmap)
# ------------------------------------------------------------------
pivot_location = df.pivot_table(
    values="mean",
    index="location",
    columns="species",
    aggfunc="sum"
)
print("\n=== Location x Species Matrix ===")
print(pivot_location.to_string())
pivot_location.to_csv("location_species_matrix.csv")

# ------------------------------------------------------------------
# 5. LGA x Species matrix
# ------------------------------------------------------------------
pivot_lga = df.pivot_table(
    values="mean",
    index="lga",
    columns="species",
    aggfunc="sum"
)
print("\n=== LGA x Species Matrix ===")
print(pivot_lga.to_string())
pivot_lga.to_csv("lga_species_matrix.csv")

# ------------------------------------------------------------------
# 6. Diversity indices per location (based on period sums)
# ------------------------------------------------------------------
def diversity_indices(abundances):
    """Calculate Shannon, Simpson, Pielou evenness from abundance vector."""
    a = np.array(abundances, dtype=float)
    a = a[a > 0]
    if len(a) == 0:
        return {"richness": 0, "shannon": 0, "simpson": 0, "pielou": 0}
    n = a.sum()
    p = a / n
    shannon = -np.sum(p * np.log(p))
    simpson = 1 - np.sum(p ** 2)
    richness = len(a)
    pielou = shannon / np.log(richness) if richness > 1 else 0
    return {
        "richness": richness,
        "shannon": round(shannon, 4),
        "simpson": round(simpson, 4),
        "pielou": round(pielou, 4),
    }

diversity_rows = []
for loc in df["location"].unique():
    sub = df[df["location"] == loc]
    species_totals = sub.groupby("species")["mean"].sum()
    idx = diversity_indices(species_totals.values)
    idx["location"] = loc
    idx["lga"] = sub["lga"].iloc[0]
    diversity_rows.append(idx)

diversity_df = pd.DataFrame(diversity_rows)[["lga", "location", "richness", "shannon", "simpson", "pielou"]]
print("\n=== Diversity Indices by Location ===")
print(diversity_df.to_string(index=False))
diversity_df.to_csv("diversity_by_location.csv", index=False)

# ------------------------------------------------------------------
# 7. Period-level correlation (n=6, descriptive only)
# ------------------------------------------------------------------
period_weather = df.groupby("period")[
    ["mean_temp_c", "mean_humidity_pct", "total_rainfall_mm", "rainy_days"]
].first()
period_abundance = df.groupby("period")["mean"].sum()

corr_df = period_weather.copy()
corr_df["total_abundance"] = period_abundance
corr_df = corr_df.reindex(period_order)

print("\n=== Period-level Correlation Matrix (n=6, descriptive only) ===")
print(corr_df.corr().round(3).to_string())
corr_df.to_csv("period_level_summary.csv")

print("\nDone. Files written:")
print("  - weather_period_aggregated.csv")
print("  - integrated_insect_weather.csv")
print("  - species_period_matrix.csv")
print("  - location_species_matrix.csv")
print("  - lga_species_matrix.csv")
print("  - diversity_by_location.csv")
print("  - period_level_summary.csv")