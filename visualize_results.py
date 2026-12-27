"""
visualize_results.py
Generates figures for the paper.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")
import seaborn as sns

df = pd.read_csv("integrated_insect_weather.csv")

period_order = ["Apr/May", "Jun/Jul", "Aug/Sep", "Oct/Nov", "Dec/Jan", "Feb/Mar"]
period_order = [p for p in period_order if p in df["period"].unique()]

# ------------------------------------------------------------------
# 1. Seasonal abundance line chart
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5))
by_period = df.groupby("period")["mean"].sum().reindex(period_order)
ax.plot(by_period.index, by_period.values, marker="o", linewidth=2, color="steelblue")
ax.set_xlabel("Sampling Period")
ax.set_ylabel("Total Mean Abundance")
ax.set_title("Seasonal Abundance of Peri-Domestic Insects (2019–2020)")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_seasonal_abundance.png", dpi=300)
plt.close()
print("Saved: fig_seasonal_abundance.png")

# ------------------------------------------------------------------
# 2. Species x Period heatmap
# ------------------------------------------------------------------
pivot_sp = df.pivot_table(values="mean", index="species",
                           columns="period", aggfunc="sum")
pivot_sp = pivot_sp.reindex(columns=period_order)
fig, ax = plt.subplots(figsize=(10, 7))
sns.heatmap(pivot_sp, annot=True, fmt=".0f", cmap="YlOrRd", ax=ax)
ax.set_title("Species x Period Mean Abundance Heatmap")
plt.tight_layout()
plt.savefig("fig_species_period_heatmap.png", dpi=300)
plt.close()
print("Saved: fig_species_period_heatmap.png")

# ------------------------------------------------------------------
# 3. LGA x Species heatmap
# ------------------------------------------------------------------
pivot_lga = df.pivot_table(values="mean", index="lga",
                            columns="species", aggfunc="sum")
fig, ax = plt.subplots(figsize=(12, 4))
sns.heatmap(pivot_lga, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
ax.set_title("LGA x Species Mean Abundance Heatmap")
plt.tight_layout()
plt.savefig("fig_lga_species_heatmap.png", dpi=300)
plt.close()
print("Saved: fig_lga_species_heatmap.png")

# ------------------------------------------------------------------
# 4. Weather by period (multi-panel)
# ------------------------------------------------------------------
weather_cols = ["mean_temp_c", "mean_humidity_pct", "total_rainfall_mm", "rainy_days"]
pw = df[df["period"].isin(period_order)].groupby("period")[weather_cols].first().reindex(period_order)

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
for ax, col in zip(axes.flat, weather_cols):
    ax.bar(pw.index, pw[col], color="steelblue", alpha=0.8)
    ax.set_title(col)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3, axis="y")
plt.suptitle("Meteorological Variables by Sampling Period")
plt.tight_layout()
plt.savefig("fig_weather_by_period.png", dpi=300)
plt.close()
print("Saved: fig_weather_by_period.png")

# ------------------------------------------------------------------
# 5. Species total abundance (bar chart)
# ------------------------------------------------------------------
species_totals = df.groupby("species")["mean"].sum().sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(species_totals.index, species_totals.values, color="darkgreen", alpha=0.8)
ax.set_xlabel("Total Mean Abundance")
ax.set_title("Total Mean Abundance by Species")
ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig("fig_species_totals.png", dpi=300)
plt.close()
print("Saved: fig_species_totals.png")

# ------------------------------------------------------------------
# 6. Period-level correlation heatmap (n=6, descriptive)
# ------------------------------------------------------------------
pw["total_abundance"] = df.groupby("period")["mean"].sum().reindex(period_order)
corr = pw.corr()
fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax)
ax.set_title("Period-level Correlation (n=6, descriptive only)")
plt.tight_layout()
plt.savefig("fig_period_correlation.png", dpi=300)
plt.close()
print("Saved: fig_period_correlation.png")

print("\nAll figures saved.")