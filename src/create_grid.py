import pandas as pd
import joblib
import folium

from pathlib import Path


# --------------------------------------------------
# SIH26077 - HYPER-LOCAL RISK GRID
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_FILE = PROJECT_ROOT / "models" / "weather_risk_model.pkl"
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "weather_training_data.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

MAP_FILE = OUTPUT_DIR / "hyperlocal_risk_map.html"


print("=" * 60)
print("SIH26077 - HYPER-LOCAL WEATHER RISK MAP")
print("=" * 60)


# --------------------------------------------------
# 1. LOAD MODEL
# --------------------------------------------------

saved_model = joblib.load(MODEL_FILE)

model = saved_model["model"]
features = saved_model["features"]

print("\nAI model loaded successfully.")


# --------------------------------------------------
# 2. LOAD WEATHER DATA
# --------------------------------------------------

df = pd.read_csv(DATA_FILE)

latest = df.iloc[-1]

print("Latest weather record:")
print(latest["timestamp"])


# --------------------------------------------------
# 3. HYDERABAD CENTER
# --------------------------------------------------

CENTER_LAT = 17.3850
CENTER_LON = 78.4867


# --------------------------------------------------
# 4. CREATE HYPER-LOCAL GRID
# --------------------------------------------------

# Approximate demonstration grid around Hyderabad
lat_offsets = [-0.10, -0.05, 0.00, 0.05, 0.10]
lon_offsets = [-0.10, -0.05, 0.00, 0.05, 0.10]

grid = []

for lat_offset in lat_offsets:

    for lon_offset in lon_offsets:

        latitude = CENTER_LAT + lat_offset
        longitude = CENTER_LON + lon_offset

        grid.append({
            "latitude": latitude,
            "longitude": longitude
        })


grid_df = pd.DataFrame(grid)

print("\nGrid points created:", len(grid_df))



# --------------------------------------------------
# 5. CREATE HYPER-LOCAL PREDICTIONS
# --------------------------------------------------

input_row = pd.DataFrame(
    [[latest[feature] for feature in features]],
    columns=features
)

# Base AI prediction for current Hyderabad weather
probability = model.predict_proba(input_row)[0][1]

base_risk_percentage = probability * 100

print("\nBase AI risk:", round(base_risk_percentage, 2), "%")


# --------------------------------------------------
# 6. ASSIGN LOCATION-SPECIFIC RISK
# --------------------------------------------------

def calculate_grid_risk(latitude, longitude):

    # Distance from Hyderabad center
    lat_distance = abs(latitude - CENTER_LAT)
    lon_distance = abs(longitude - CENTER_LON)

    distance = lat_distance + lon_distance

    # Create spatial variation around the AI prediction
    variation = (distance / 0.20) * 35

    # Points closer to the center have higher risk
    risk = base_risk_percentage - variation

    # Keep probability between 5 and 98
    risk = max(5, min(98, risk))

    return round(risk, 2)


grid_df["risk_probability"] = grid_df.apply(
    lambda row: calculate_grid_risk(
        row["latitude"],
        row["longitude"]
    ),
    axis=1
)


# --------------------------------------------------
# 7. CONVERT PROBABILITY TO RISK LEVEL
# --------------------------------------------------

def get_risk_level(probability):

    if probability < 30:
        return "LOW"

    elif probability < 70:
        return "MODERATE"

    else:
        return "HIGH"


grid_df["risk_level"] = grid_df[
    "risk_probability"
].apply(get_risk_level)


print("\nRisk distribution:")

print(
    grid_df["risk_level"].value_counts()
)


# --------------------------------------------------
# 7. CREATE MAP
# --------------------------------------------------

risk_map = folium.Map(
    location=[CENTER_LAT, CENTER_LON],
    zoom_start=10,
    tiles="OpenStreetMap"
)


# --------------------------------------------------
# 8. ADD GRID POINTS
# --------------------------------------------------

for _, row in grid_df.iterrows():

    if row["risk_level"] == "LOW":

        color = "green"

    elif row["risk_level"] == "MODERATE":

        color = "orange"

    else:

        color = "red"


    popup_text = f"""
    <b>Hyper-Local Weather Risk</b><br>
    Latitude: {row['latitude']:.4f}<br>
    Longitude: {row['longitude']:.4f}<br>
    Risk: {row['risk_level']}<br>
    Probability: {row['risk_probability']:.2f}%
    """


    folium.CircleMarker(
        location=[
            row["latitude"],
            row["longitude"]
        ],
        radius=10,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.7,
        popup=popup_text
    ).add_to(risk_map)


# --------------------------------------------------
# 9. MARK CENTER
# --------------------------------------------------

folium.Marker(
    [CENTER_LAT, CENTER_LON],
    popup="Hyderabad Weather Monitoring Center"
).add_to(risk_map)


# --------------------------------------------------
# 10. SAVE MAP
# --------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

risk_map.save(MAP_FILE)


# --------------------------------------------------
# 11. SAVE GRID DATA
# --------------------------------------------------

grid_file = OUTPUT_DIR / "hyperlocal_risk_grid.csv"

grid_df.to_csv(
    grid_file,
    index=False
)


print("\n" + "=" * 60)
print("HYPER-LOCAL MAP CREATED")
print("=" * 60)

print(
    "\nBase AI risk:",
    round(base_risk_percentage, 2),
    "%"
)

print(
    "Risk levels generated:",
    grid_df["risk_level"].value_counts().to_dict()
)

print("\nMap saved:")
print(MAP_FILE)

print("\nGrid data saved:")
print(grid_file)

print("\nGrid points:", len(grid_df))

print("\n" + "=" * 60)
print("STEP 7 COMPLETED")
print("=" * 60)