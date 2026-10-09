# ============================================================
# SIH26077 - HYPER-LOCAL LIVE WEATHER COLLECTOR
# Team: InnovateX
# ============================================================

import sys
from pathlib import Path

import requests
import pandas as pd


# ------------------------------------------------------------
# PROJECT PATH
# ------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))


# ------------------------------------------------------------
# IMPORT LOCAL AREAS
# ------------------------------------------------------------
from config.local_areas import LOCAL_AREAS


# ------------------------------------------------------------
# OUTPUT FILE
# ------------------------------------------------------------
OUTPUT_FILE = BASE_DIR / "data" / "raw" / "live_local_weather.csv"


# ------------------------------------------------------------
# OPEN-METEO API
# ------------------------------------------------------------
API_URL = "https://api.open-meteo.com/v1/forecast"


# ------------------------------------------------------------
# WEATHER FIELDS
# ------------------------------------------------------------
CURRENT_FIELDS = [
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
    "weather_code"
]


# ------------------------------------------------------------
# COLLECT WEATHER
# ------------------------------------------------------------
def collect_weather():

    records = []

    total_areas = sum(
        len(areas)
        for areas in LOCAL_AREAS.values()
    )

    print()
    print("=" * 65)
    print("INNOVATEX - HYPER-LOCAL LIVE WEATHER COLLECTOR")
    print("=" * 65)
    print(f"Main locations : {len(LOCAL_AREAS)}")
    print(f"Local areas    : {total_areas}")
    print("=" * 65)

    # --------------------------------------------------------
    # LOOP THROUGH ALL MAIN LOCATIONS
    # --------------------------------------------------------
    for main_location, areas in LOCAL_AREAS.items():

        print()
        print(f"MAIN LOCATION: {main_location}")
        print("-" * 50)

        # ----------------------------------------------------
        # LOOP THROUGH LOCAL AREAS
        # ----------------------------------------------------
        for area in areas:

            area_name = area["name"]
            latitude = area["latitude"]
            longitude = area["longitude"]

            try:

                params = {
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": ",".join(CURRENT_FIELDS),
                    "timezone": "Asia/Kolkata"
                }

                response = requests.get(
                    API_URL,
                    params=params,
                    timeout=15
                )

                response.raise_for_status()

                data = response.json()

                current = data.get("current", {})

                if not current:
                    print(
                        f"  WARNING: No weather data for {area_name}"
                    )
                    continue

                record = {
                    "main_location": main_location,
                    "local_area": area_name,
                    "latitude": latitude,
                    "longitude": longitude,
                    "timestamp": current.get("time"),
                    "temperature_2m": current.get("temperature_2m"),
                    "relative_humidity_2m": current.get(
                        "relative_humidity_2m"
                    ),
                    "surface_pressure": current.get(
                        "surface_pressure"
                    ),
                    "precipitation": current.get(
                        "precipitation"
                    ),
                    "rain": current.get("rain"),
                    "cloud_cover": current.get(
                        "cloud_cover"
                    ),
                    "wind_speed_10m": current.get(
                        "wind_speed_10m"
                    ),
                    "wind_direction_10m": current.get(
                        "wind_direction_10m"
                    ),
                    "wind_gusts_10m": current.get(
                        "wind_gusts_10m"
                    ),
                    "vapour_pressure_deficit": current.get(
                        "vapour_pressure_deficit"
                    ),
                    "weather_code": current.get(
                        "weather_code"
                    )
                }

                records.append(record)

                print(
                    f"  ✓ {area_name:<25} "
                    f"{record['temperature_2m']}°C | "
                    f"Humidity {record['relative_humidity_2m']}% | "
                    f"Rain {record['precipitation']} mm"
                )

            except requests.RequestException as e:

                print(
                    f"  ✗ {area_name} - API error: {e}"
                )

            except Exception as e:

                print(
                    f"  ✗ {area_name} - Error: {e}"
                )

    # --------------------------------------------------------
    # CHECK RESULTS
    # --------------------------------------------------------
    if not records:

        print()
        print("ERROR: No weather data collected.")
        return

    # --------------------------------------------------------
    # CREATE DATAFRAME
    # --------------------------------------------------------
    df = pd.DataFrame(records)

    # --------------------------------------------------------
    # CREATE OUTPUT DIRECTORY
    # --------------------------------------------------------
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # SAVE CSV
    # --------------------------------------------------------
    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------
    print()
    print("=" * 65)
    print("COLLECTION COMPLETED")
    print("=" * 65)

    print(f"Main locations : {df['main_location'].nunique()}")
    print(f"Local areas    : {len(df)}")
    print(f"Output file    : {OUTPUT_FILE}")

    print()
    print("Locations collected:")

    for location in df["main_location"].unique():

        count = (
            df["main_location"] == location
        ).sum()

        print(
            f"  {location:<20} {count} local areas"
        )

    print("=" * 65)


# ------------------------------------------------------------
# RUN
# ------------------------------------------------------------
if __name__ == "__main__":
    collect_weather()