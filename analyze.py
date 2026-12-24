# analyze.py
# Summary: km since the last service is the strongest breakdown signal (r = +0.40), then average
# daily km (+0.25) and load factor (+0.22). Total mileage (r = 0.00) and age (r = -0.00) do NOT
# separate broken-down cars from the rest, so the "older, high-mileage cars break down" idea is wrong.
#
# Ranks the cars by breakdown risk (0-100) so the fleet team can fix the risky ones before the
# 80% rule would flag them.

import pandas as pd

FACTORS = ["km_since_service", "avg_daily_km", "load_factor"]

df = pd.read_csv("fleet_history.csv")

# 1. Which columns separate the cars that broke down from the rest?
print("Correlation with broke_down:")
correlations = df.drop(columns="car_id").corr()["broke_down"].drop("broke_down")
print(correlations.round(3).to_string())

print("\nColumn means, by outcome (0 = ok, 1 = broke down):")
print(df.groupby("broke_down").mean(numeric_only=True).round(2).T.to_string())

# 2. Breakdown rate by km since service.
bands = pd.cut(df["km_since_service"], [-1, 5000, 10000, 12000, 20000],
               labels=["0-5000", "5001-10000", "10001-12000", "over 12000"])
print("\nBreakdown rate by km since service (12000 km is the 80% flag):")
print(df.groupby(bands, observed=True)["broke_down"].agg(rate="mean", cars="count").round(2).to_string())

flagged = df["km_since_service"] >= 12000
print(f"\n80% rule flags {flagged.sum()} cars and catches {df.loc[flagged, 'broke_down'].sum()} "
      f"of {df['broke_down'].sum()} breakdowns; {df.loc[~flagged, 'broke_down'].sum()} happen below it.")

# 3. Impossible rows: more km since service than the car has ever driven.
bad = df[df["km_since_service"] > df["odometer_km"]]
print("\nImpossible rows (km_since_service > odometer_km), data to double-check:")
print(bad[["car_id", "odometer_km", "km_since_service"]].to_string(index=False))

# 4. Risk score 0-100: each factor scaled 0-1, weighted by how strongly it tracks breakdowns.
weights = correlations[FACTORS] / correlations[FACTORS].sum()
scaled = (df[FACTORS] - df[FACTORS].min()) / (df[FACTORS].max() - df[FACTORS].min())
df["risk"] = (scaled * weights).sum(axis=1) * 100
df["impossible_data"] = df["car_id"].isin(bad["car_id"])

ranked = df.sort_values("risk", ascending=False)
print("\nCars ranked by risk, highest first (top 20):")
print(ranked[["car_id", "risk", "km_since_service", "avg_daily_km", "load_factor", "broke_down",
              "impossible_data"]].head(20).round(1).to_string(index=False))

top = ranked.head(26)
print(f"\nOf the 26 highest-risk cars, {top['broke_down'].sum()} actually broke down "
      f"(fleet-wide rate: {df['broke_down'].mean():.0%}).")
