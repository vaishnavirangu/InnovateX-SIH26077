import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# SIH26077 - DATA PREPARATION
# --------------------------------------------------

INPUT_FILE = Path("data/raw/hyderabad_weather.csv")
OUTPUT_DIR = Path("data/processed")
OUTPUT_FILE = OUTPUT_DIR / "weather_training_data.csv"

print("=" * 60)
print("SIH26077 - DATA PREPARATION")
print("=" * 60)

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

print("\nOriginal dataset:")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# --------------------------------------------------
# 2. CONVERT TIMESTAMP
# --------------------------------------------------

df["timestamp"] = pd.to_datetime(df["timestamp"])

# Sort chronologically
df = df.sort_values("timestamp").reset_index(drop=True)

# --------------------------------------------------
# 3. CREATE TIME FEATURES
# --------------------------------------------------

df["hour"] = df["timestamp"].dt.hour
df["day"] = df["timestamp"].dt.day
df["month"] = df["timestamp"].dt.month
df["day_of_week"] = df["timestamp"].dt.dayofweek

# Cyclic representation of hour
df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)

# --------------------------------------------------
# 4. CREATE WEATHER CHANGE FEATURES
# --------------------------------------------------

# Change during previous hour
df["temperature_change"] = df["temperature_2m"].diff()

df["pressure_change"] = df["surface_pressure"].diff()

df["humidity_change"] = df["relative_humidity_2m"].diff()

df["wind_change"] = df["wind_speed_10m"].diff()

# --------------------------------------------------
# 5. ROLLING WEATHER FEATURES
# --------------------------------------------------

df["rain_3h"] = (
    df["precipitation"]
    .rolling(window=3, min_periods=1)
    .sum()
)

df["rain_6h"] = (
    df["precipitation"]
    .rolling(window=6, min_periods=1)
    .sum()
)

df["wind_gust_3h_max"] = (
    df["wind_gusts_10m"]
    .rolling(window=3, min_periods=1)
    .max()
)

df["pressure_3h_change"] = (
    df["surface_pressure"]
    - df["surface_pressure"].shift(3)
)

# --------------------------------------------------
# 6. HANDLE MISSING VALUES CREATED BY DIFFERENCES
# --------------------------------------------------

df = df.replace([np.inf, -np.inf], np.nan)

df = df.bfill().ffill()

# --------------------------------------------------
# 7. CREATE DEMONSTRATION SEVERE-WEATHER TARGET
# --------------------------------------------------
#
# IMPORTANT:
# This is a prototype/event-risk label, not an
# official meteorological warning classification.
#
# We mark an hour as elevated risk when rainfall,
# wind gusts, cloud cover and humidity indicate
# stronger weather conditions.
# --------------------------------------------------

risk_score = (
    (df["precipitation"] >= 2.0).astype(int)
    + (df["wind_gusts_10m"] >= 40).astype(int)
    + (df["cloud_cover"] >= 90).astype(int)
    + (df["relative_humidity_2m"] >= 80).astype(int)
)

df["severe_weather"] = (risk_score >= 2).astype(int)

# --------------------------------------------------
# 8. CREATE RISK LEVEL
# --------------------------------------------------

df["risk_score"] = risk_score

df["risk_level"] = pd.cut(
    df["risk_score"],
    bins=[-1, 0, 1, 4],
    labels=["LOW", "MODERATE", "HIGH"]
)

# --------------------------------------------------
# 9. SAVE PROCESSED DATA
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df.to_csv(OUTPUT_FILE, index=False)

# --------------------------------------------------
# 10. DISPLAY RESULTS
# --------------------------------------------------

print("\nProcessed dataset:")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\nTarget distribution:")
print(df["severe_weather"].value_counts())

print("\nRisk-level distribution:")
print(df["risk_level"].value_counts())

print("\nNew features:")
new_features = [
    "hour",
    "day",
    "month",
    "day_of_week",
    "hour_sin",
    "hour_cos",
    "temperature_change",
    "pressure_change",
    "humidity_change",
    "wind_change",
    "rain_3h",
    "rain_6h",
    "wind_gust_3h_max",
    "pressure_3h_change",
    "risk_score",
    "risk_level",
    "severe_weather"
]

for feature in new_features:
    print(" -", feature)

print("\nSaved:")
print(OUTPUT_FILE)

print("\n" + "=" * 60)
print("DATA PREPARATION COMPLETED")
print("=" * 60)