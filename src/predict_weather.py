import pandas as pd
import joblib
from pathlib import Path

# --------------------------------------------------
# SIH26077 - WEATHER RISK PREDICTION ENGINE
# --------------------------------------------------

MODEL_FILE = Path("models/weather_risk_model.pkl")
DATA_FILE = Path("data/processed/weather_training_data.csv")


print("=" * 60)
print("SIH26077 - WEATHER RISK PREDICTION")
print("=" * 60)


# --------------------------------------------------
# 1. LOAD MODEL
# --------------------------------------------------

saved_model = joblib.load(MODEL_FILE)

model = saved_model["model"]
features = saved_model["features"]

print("\nAI model loaded successfully!")


# --------------------------------------------------
# 2. LOAD WEATHER DATA
# --------------------------------------------------

df = pd.read_csv(DATA_FILE)

# Use the latest available weather record
latest = df.iloc[-1]


print("\nLocation: Hyderabad")
print("Time:", latest["timestamp"])


# --------------------------------------------------
# 3. PREPARE INPUT
# --------------------------------------------------

input_data = pd.DataFrame(
    [[latest[feature] for feature in features]],
    columns=features
)


# --------------------------------------------------
# 4. PREDICT PROBABILITY
# --------------------------------------------------

probability = model.predict_proba(input_data)[0][1]

risk_percentage = probability * 100


# --------------------------------------------------
# 5. DETERMINE RISK LEVEL
# --------------------------------------------------

if risk_percentage < 30:
    risk_level = "LOW"
    warning = "No significant severe-weather risk detected."

elif risk_percentage < 70:
    risk_level = "MODERATE"
    warning = "Weather conditions require monitoring."

else:
    risk_level = "HIGH"
    warning = "Severe-weather conditions detected. Early warning recommended."


# --------------------------------------------------
# 6. DISPLAY RESULT
# --------------------------------------------------

print("\n" + "=" * 60)
print("PREDICTION RESULT")
print("=" * 60)

print("\nRisk Probability :", round(risk_percentage, 2), "%")
print("Risk Level       :", risk_level)
print("Warning          :", warning)


# --------------------------------------------------
# 7. CURRENT WEATHER CONDITIONS
# --------------------------------------------------

print("\nCURRENT CONDITIONS")
print("-" * 60)

print(
    "Temperature      :",
    latest["temperature_2m"],
    "°C"
)

print(
    "Humidity         :",
    latest["relative_humidity_2m"],
    "%"
)

print(
    "Rainfall         :",
    latest["precipitation"],
    "mm"
)

print(
    "Wind Speed       :",
    latest["wind_speed_10m"],
    "km/h"
)

print(
    "Wind Gust        :",
    latest["wind_gusts_10m"],
    "km/h"
)

print(
    "Cloud Cover      :",
    latest["cloud_cover"],
    "%"
)

print(
    "Surface Pressure :",
    latest["surface_pressure"],
    "hPa"
)


print("\n" + "=" * 60)
print("PREDICTION COMPLETED")
print("=" * 60)