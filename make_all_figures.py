"""
make_all_figures.py
Produces all figures for the paper.

Inputs (must exist in working directory):
  - integrated_insect_weather.csv
  - species_period_matrix.csv
  - lga_species_matrix.csv
  - diversity_by_location.csv
  - weather_period_aggregated.csv
  - period_level_summary.csv
  - model_comparison.csv
  - best_model_fixed_effects.csv

Outputs (all 300 dpi PNG):
  - fig_study_map.png               (from make_study_map.py)
  - fig_study_map_inset.png         (from make_study_map.py)
  - fig_weather_by_period.png
  - fig_species_period_heatmap.png
  - fig_lga_species_heatmap.png
  - fig_seasonal_abundance.png
  - fig_species_totals.png
  - fig_diversity_by_location.png
  - fig_model_comparison.png
  - fig_period_correlation.png
  - fig_fixed_effects.png
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
})

df = pd.read_csv("integrated_insect_weather.csv")
period_order = ["Apr/May", "Jun/Jul", "Aug/Sep", "Oct/Nov", "Dec/Jan", "Feb/Mar"]
period_order = [p for p in period_order if p in df["period"].unique()]

# ------------------------------------------------------------------
# 1. Weather by period (multi-panel)
# ------------------------------------------------------------------
weather_cols = ["mean_temp_c", "mean_humidity_pct", "total_rainfall_mm", "rainy_days"]
pw = df.groupby("period")[weather_cols].first().reindex(period_order)
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
for ax, col in zip(axes.flat, weather_cols):
    ax.bar(pw.index, pw[col], color="steelblue", alpha=0.85, edgecolor="black")
    ax.set_title(col.replace("_", " ").title())
    ax.tick_params(axis="x", rotation=45)
    ax.grid(alpha=0.3, axis="y")
plt.suptitle("Meteorological Variables by Sampling Period (AIFCE Owerri Station)",
             fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("fig_weather_by_period.png", dpi=300)
plt.close()
print("Saved: fig_weather_by_period.png")

# ------------------------------------------------------------------
# 2. Species x Period heatmap
# ------------------------------------------------------------------
pivot_sp = df.pivot_table(values="mean", index="species",
                           columns="period", aggfunc="sum")
pivot_sp = pivot_sp.reindex(columns=period_order)
fig, ax = plt.subplots(figsize=(10, 7))
sns.heatmap(pivot_sp, annot=True, fmt=".0f", cmap="YlOrRd",
            linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Total mean abundance"})
ax.set_title("Species × Period Mean Abundance Heatmap")
ax.set_xlabel("Sampling period")
ax.set_ylabel("Species")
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
sns.heatmap(pivot_lga, annot=True, fmt=".0f", cmap="YlGnBu",
            linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Total mean abundance"})
ax.set_title("LGA × Species Mean Abundance Heatmap")
ax.set_xlabel("Species")
ax.set_ylabel("Local Government Area")
plt.tight_layout()
plt.savefig("fig_lga_species_heatmap.png", dpi=300)
plt.close()
print("Saved: fig_lga_species_heatmap.png")

# ------------------------------------------------------------------
# 4. Seasonal abundance line chart
# ------------------------------------------------------------------
by_period = df.groupby("period")["mean"].sum().reindex(period_order)
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(by_period.index, by_period.values, marker="o", linewidth=2.5,
        markersize=9, color="steelblue", markeredgecolor="black")
for x, y in zip(by_period.index, by_period.values):
    ax.annotate(f"{int(y)}", (x, y), textcoords="offset points",
                xytext=(0, 10), ha="center", fontsize=9)
ax.set_xlabel("Sampling period")
ax.set_ylabel("Total mean abundance (sum across species & locations)")
ax.set_title("Seasonal Abundance of Peri-Domestic Insects (2019–2020)")
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("fig_seasonal_abundance.png", dpi=300)
plt.close()
print("Saved: fig_seasonal_abundance.png")

# ------------------------------------------------------------------
# 5. Species totals (horizontal bar)
# ------------------------------------------------------------------
species_totals = df.groupby("species")["mean"].sum().sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(species_totals.index, species_totals.values,
        color="darkgreen", alpha=0.85, edgecolor="black")
for i, (sp, val) in enumerate(species_totals.items()):
    ax.text(val + 10, i, f"{int(val)}", va="center", fontsize=9)
ax.set_xlabel("Total mean abundance (all locations, all periods)")
ax.set_title("Total Mean Abundance by Species")
ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig("fig_species_totals.png", dpi=300)
plt.close()
print("Saved: fig_species_totals.png")

# ------------------------------------------------------------------
# 6. Diversity by location (4-panel)
# ------------------------------------------------------------------
div = pd.read_csv("diversity_by_location.csv")
div = div.sort_values("shannon", ascending=True)
fig, axes = plt.subplots(1, 4, figsize=(14, 5), sharey=True)
metrics = ["richness", "shannon", "simpson", "pielou"]
titles = ["Richness", "Shannon H′", "Simpson 1−D", "Pielou J′"]
colors = ["#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd"]
for ax, metric, title, color in zip(axes, metrics, titles, colors):
    ax.barh(div["location"], div[metric], color=color, alpha=0.85, edgecolor="black")
    ax.set_title(title)
    ax.set_xlabel(metric)
    ax.grid(alpha=0.3, axis="x")
plt.suptitle("Diversity Indices by Location", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("fig_diversity_by_location.png", dpi=300)
plt.close()
print("Saved: fig_diversity_by_location.png")

# ------------------------------------------------------------------
# 7. Model comparison (AIC/BIC)
# ------------------------------------------------------------------
comp = pd.read_csv("model_comparison.csv")
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(comp))
width = 0.35
ax.bar(x - width / 2, comp["AIC"], width, label="AIC", color="#1f77b4", edgecolor="black")
ax.bar(x + width / 2, comp["BIC"], width, label="BIC", color="#ff7f0e", edgecolor="black")
ax.set_xticks(x)
ax.set_xticklabels(comp["model"], rotation=20, ha="right")
ax.set_ylabel("Information criterion (lower is better)")
ax.set_title("Model Comparison: AIC and BIC")
ax.legend()
ax.grid(alpha=0.3, axis="y")
for i, (a, b) in enumerate(zip(comp["AIC"], comp["BIC"])):
    ax.text(i - width / 2, a + 10, f"{a:.0f}", ha="center", fontsize=8)
    ax.text(i + width / 2, b + 10, f"{b:.0f}", ha="center", fontsize=8)
plt.tight_layout()
plt.savefig("fig_model_comparison.png", dpi=300)
plt.close()
print("Saved: fig_model_comparison.png")

# ------------------------------------------------------------------
# 8. Period-level correlation heatmap (descriptive, n=6)
# ------------------------------------------------------------------
corr_df = pd.read_csv("period_level_summary.csv", index_col=0)
corr_df = corr_df.reindex(period_order)
corr = corr_df.corr()
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
            square=True, linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Pearson r"})
ax.set_title("Period-level Correlation (n = 6; descriptive only)")
plt.tight_layout()
plt.savefig("fig_period_correlation.png", dpi=300)
plt.close()
print("Saved: fig_period_correlation.png")

# ------------------------------------------------------------------
# 9. Fixed effects forest plot (M2 weather coefficients)
# ------------------------------------------------------------------
fe = pd.read_csv("best_model_fixed_effects.csv")
# Filter to weather terms and intercept for readability
fe_weather = fe[fe["parameter"].isin([
    "Intercept", "mean_temp_c_z", "mean_humidity_pct_z",
    "total_rainfall_mm_z", "rainy_days_z"
])].copy()
fe_weather["ci_low"] = fe_weather["estimate"] - 1.96 * fe_weather["std_error"]
fe_weather["ci_high"] = fe_weather["estimate"] + 1.96 * fe_weather["std_error"]
fe_weather = fe_weather.iloc[::-1]  # reverse for display order

fig, ax = plt.subplots(figsize=(9, 5))
y_pos = np.arange(len(fe_weather))
ax.errorbar(fe_weather["estimate"], y_pos,
            xerr=1.96 * fe_weather["std_error"],
            fmt="o", color="darkred", ecolor="gray",
            capsize=5, markersize=9, linewidth=1.5)
ax.axvline(0, color="black", linestyle="--", linewidth=1.0, alpha=0.7)
ax.set_yticks(y_pos)
ax.set_yticklabels(fe_weather["parameter"])
ax.set_xlabel("Estimate (standardized units; 95% CI)")
ax.set_title("Fixed Effects: Weather Predictors of Mean Abundance (M2)")
ax.grid(alpha=0.3, axis="x")
plt.tight_layout()
plt.savefig("fig_fixed_effects.png", dpi=300)
plt.close()
print("Saved: fig_fixed_effects.png")

print("\nAll figures generated.")