import requests
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# SIH26077 - Weather Data Downloader
# --------------------------------------------------

# Hyderabad coordinates
LATITUDE = 17.3850
LONGITUDE = 78.4867

# We will start with one month of historical data.
START_DATE = "2025-08-01"
END_DATE = "2025-08-31"

# Open-Meteo historical weather API
URL = "https://archive-api.open-meteo.com/v1/archive"

# Weather variables we need for our first prototype
PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": START_DATE,
    "end_date": END_DATE,
    "hourly": ",".join([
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
        "et0_fao_evapotranspiration"
    ]),
    "timezone": "Asia/Kolkata"
}

print("==========================================")
print(" SIH26077 - WEATHER DATA DOWNLOAD")
print("==========================================")
print()

print("Location : Hyderabad")
print("Latitude :", LATITUDE)
print("Longitude:", LONGITUDE)
print("Period   :", START_DATE, "to", END_DATE)
print()

print("Connecting to weather data service...")

response = requests.get(URL, params=PARAMS, timeout=60)

if response.status_code != 200:
    print("ERROR: Could not download weather data.")
    print("Status code:", response.status_code)
    print(response.text)
    raise SystemExit

data = response.json()

# Convert hourly data to DataFrame
hourly = data["hourly"]

df = pd.DataFrame(hourly)

# Rename time column
df.rename(columns={"time": "timestamp"}, inplace=True)

# Convert timestamp to datetime
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Create output directory
output_dir = Path("data/raw")
output_dir.mkdir(parents=True, exist_ok=True)

# Save CSV
output_file = output_dir / "hyderabad_weather.csv"

df.to_csv(output_file, index=False)

print()
print("==========================================")
print(" DOWNLOAD SUCCESSFUL")
print("==========================================")
print()

print("Rows:", len(df))
print("Columns:", len(df.columns))

print()
print("Columns received:")
for column in df.columns:
    print(" -", column)

print()
print("Saved file:")
print(output_file)

print()
print("First 5 records:")
print(df.head())