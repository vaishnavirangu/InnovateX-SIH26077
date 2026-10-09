import pandas as pd
import joblib

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)
from sklearn.model_selection import train_test_split


# --------------------------------------------------
# SIH26077 - MODEL TRAINING
# --------------------------------------------------

INPUT_FILE = Path("data/processed/weather_training_data.csv")
MODEL_DIR = Path("models")
MODEL_FILE = MODEL_DIR / "weather_risk_model.pkl"


print("=" * 60)
print("SIH26077 - AI MODEL TRAINING")
print("=" * 60)


# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

print("\nDataset loaded")
print("Rows:", len(df))
print("Columns:", len(df.columns))


# --------------------------------------------------
# 2. SELECT FEATURES
# --------------------------------------------------

features = [
    "temperature_2m",
    "relative_humidity_2m",
    "surface_pressure",
    "precipitation",
    "rain",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "vapour_pressure_deficit",
    "weather_code",
    "et0_fao_evapotranspiration",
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
    "pressure_3h_change"
]

X = df[features]
y = df["severe_weather"]


print("\nFeatures:", len(features))
print("Target: severe_weather")


# --------------------------------------------------
# 3. SPLIT DATA
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining samples:", len(X_train))
print("Testing samples :", len(X_test))


# --------------------------------------------------
# 4. CREATE RANDOM FOREST MODEL
# --------------------------------------------------

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    min_samples_split=5,
    random_state=42,
    class_weight="balanced"
)


print("\nTraining Random Forest...")
model.fit(X_train, y_train)

print("Training completed!")


# --------------------------------------------------
# 5. PREDICT
# --------------------------------------------------

y_pred = model.predict(X_test)


# --------------------------------------------------
# 6. EVALUATE
# --------------------------------------------------

accuracy = accuracy_score(y_test, y_pred)

print("\n" + "=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print("\nAccuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))


# --------------------------------------------------
# 7. FEATURE IMPORTANCE
# --------------------------------------------------

importance = pd.DataFrame({
    "feature": features,
    "importance": model.feature_importances_
})

importance = importance.sort_values(
    by="importance",
    ascending=False
)

print("\nTop 10 Important Features:")
print(importance.head(10).to_string(index=False))


# --------------------------------------------------
# 8. SAVE MODEL
# --------------------------------------------------

MODEL_DIR.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_FILE
)

print("\nModel saved to:")
print(MODEL_FILE)

print("\n" + "=" * 60)
print("MODEL TRAINING COMPLETED")
print("=" * 60)