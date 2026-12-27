"""
model_mixed_effects.py
Linear mixed-effects models for mean abundance (continuous response).

Note: Weather variables are period-level aggregates, so C(period) and
weather variables are perfectly collinear. Model 3 (Weather + Species + Period)
is therefore omitted. Meaningful models are M1 (period absorbs weather),
M2 (weather replaces period), and M3 (M2 + LGA).

AIC/BIC are computed manually from llf because statsmodels MixedLM
returns NaN for .aic and .bic under REML.
"""
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import warnings
warnings.filterwarnings("ignore")

df = pd.read_csv("integrated_insect_weather.csv")

df["species"] = df["species"].astype("category")
df["location"] = df["location"].astype("category")
df["lga"] = df["lga"].astype("category")
df["period"] = df["period"].astype("category")

print(f"Rows: {len(df)}")
print(f"Locations: {df['location'].nunique()}")
print(f"Species: {df['species'].nunique()}")
print(f"Periods: {df['period'].nunique()}")

# Standardize meteorological variables
for col in ["mean_temp_c", "mean_humidity_pct", "total_rainfall_mm", "rainy_days"]:
    df[col + "_z"] = (df[col] - df[col].mean()) / df[col].std()

# ------------------------------------------------------------------
# Model 0: Null
# ------------------------------------------------------------------
print("\n" + "="*70)
print("MODEL 0: Null (intercept + random location)")
print("="*70)
m0 = smf.mixedlm("mean ~ 1", data=df, groups=df["location"]).fit()
print(m0.summary())

# ------------------------------------------------------------------
# Model 1: Species + Period
# ------------------------------------------------------------------
print("\n" + "="*70)
print("MODEL 1: Species + Period (no weather)")
print("="*70)
m1 = smf.mixedlm("mean ~ C(species) + C(period)", data=df, groups=df["location"]).fit()
print(m1.summary())

# ------------------------------------------------------------------
# Model 2: Weather + Species
# ------------------------------------------------------------------
print("\n" + "="*70)
print("MODEL 2: Weather + Species (no period, no LGA)")
print("="*70)
m2 = smf.mixedlm(
    "mean ~ mean_temp_c_z + mean_humidity_pct_z + total_rainfall_mm_z + rainy_days_z + C(species)",
    data=df,
    groups=df["location"]
).fit()
print(m2.summary())

# ------------------------------------------------------------------
# Model 3: Weather + Species + LGA
# ------------------------------------------------------------------
print("\n" + "="*70)
print("MODEL 3: Weather + Species + LGA")
print("="*70)
m3 = smf.mixedlm(
    "mean ~ mean_temp_c_z + mean_humidity_pct_z + total_rainfall_mm_z + rainy_days_z + C(species) + C(lga)",
    data=df,
    groups=df["location"]
).fit()
print(m3.summary())

# ------------------------------------------------------------------
# Model comparison with manually computed AIC/BIC
# ------------------------------------------------------------------
print("\n" + "="*70)
print("MODEL COMPARISON (AIC/BIC computed from llf)")
print("="*70)

n_obs = len(df)

def calc_aic(llf, k):
    return -2 * llf + 2 * k

def calc_bic(llf, k, n):
    return -2 * llf + k * np.log(n)

models = {
    "M0 Null": m0,
    "M1 Species+Period": m1,
    "M2 Weather+Species": m2,
    "M3 Weather+Species+LGA": m3,
}

comparison = []
for name, m in models.items():
    k = len(m.params) + 1  # fixed params + random-effect variance
    aic = calc_aic(m.llf, k)
    bic = calc_bic(m.llf, k, n_obs)
    comparison.append({
        "model": name,
        "AIC": round(aic, 1),
        "BIC": round(bic, 1),
        "log_likelihood": round(m.llf, 1),
        "n_params": k,
    })

comp_df = pd.DataFrame(comparison)
print(comp_df.to_string(index=False))
comp_df.to_csv("model_comparison.csv", index=False)

# ------------------------------------------------------------------
# Best weather model among M2, M3
# ------------------------------------------------------------------
candidate_names = ["M2 Weather+Species", "M3 Weather+Species+LGA"]
candidate_subset = comp_df[comp_df["model"].isin(candidate_names)]
candidate_idx = candidate_subset["AIC"].idxmin()
best_model_name = comp_df.loc[candidate_idx, "model"]
best_model = models[best_model_name]

print(f"\nBest weather model by AIC: {best_model_name}")
print("\nFixed effects:")
print(best_model.params.round(4).to_string())
print("\nStandard errors:")
print(best_model.bse.round(4).to_string())
print("\nP-values:")
print(best_model.pvalues.round(4).to_string())

fe = pd.DataFrame({
    "parameter": best_model.params.index,
    "estimate": best_model.params.values,
    "std_error": best_model.bse.values,
    "p_value": best_model.pvalues.values,
})
fe.to_csv("best_model_fixed_effects.csv", index=False)

# ------------------------------------------------------------------
# Save M1 fixed effects separately (period-based model)
# ------------------------------------------------------------------
fe_m1 = pd.DataFrame({
    "parameter": m1.params.index,
    "estimate": m1.params.values,
    "std_error": m1.bse.values,
    "p_value": m1.pvalues.values,
})
fe_m1.to_csv("m1_species_period_fixed_effects.csv", index=False)

# ------------------------------------------------------------------
# Save M2 fixed effects (weather-based model)
# ------------------------------------------------------------------
fe_m2 = pd.DataFrame({
    "parameter": m2.params.index,
    "estimate": m2.params.values,
    "std_error": m2.bse.values,
    "p_value": m2.pvalues.values,
})
fe_m2.to_csv("m2_weather_species_fixed_effects.csv", index=False)

print("\nSaved files:")
print("  - model_comparison.csv")
print("  - best_model_fixed_effects.csv")
print("  - m1_species_period_fixed_effects.csv")
print("  - m2_weather_species_fixed_effects.csv")