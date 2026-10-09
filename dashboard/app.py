from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.requests import Request

import pandas as pd
import numpy as np
import joblib
from pathlib import Path

from dashboard.live_weather_engine import get_live_points


# ============================================================
# SIH26077 - AI-DRIVEN HYPER-LOCAL EARLY WARNING SYSTEM
# TEAM: InnovateX
# ============================================================


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_FILE = (
    BASE_DIR
    / "models"
    / "weather_risk_model.pkl"
)

WEATHER_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "hyderabad_weather.csv"
)

LIVE_WEATHER_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "live_weather.csv"
)

LOCAL_WEATHER_FILE = (
    BASE_DIR
    / "data"
    / "raw"
    / "live_local_weather.csv"
)

GRID_FILE = (
    BASE_DIR
    / "outputs"
    / "hyperlocal_risk_grid.csv"
)

TEMPLATE_DIR = (
    BASE_DIR
    / "dashboard"
    / "templates"
)

STATIC_DIR = (
    BASE_DIR
    / "dashboard"
    / "static"
)


# ============================================================
# 2. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="SIH26077 Weather Warning System",
    description=(
        "AI-driven hyper-local severe weather "
        "nowcasting prototype"
    ),
    version="1.0"
)


# ============================================================
# 3. STATIC FILES
# ============================================================

app.mount(
    "/static",
    StaticFiles(
        directory=str(STATIC_DIR)
    ),
    name="static"
)


# ============================================================
# 4. HTML TEMPLATES
# ============================================================

templates = Jinja2Templates(directory="dashboard/templates")

# ============================================================
# 5. GLOBAL DATA
# ============================================================

model = None
features = []

weather_df = None
live_weather_df = None
local_weather_df = None
grid_df = None

# Keeps track of the currently selected location.
# Useful for old frontend calls which do not pass location.
CURRENT_LOCATION = "Hyderabad"


# ============================================================
# 6. HELPER FUNCTIONS
# ============================================================

def clean_value(value):
    if pd.isna(value):
        return None

    if isinstance(value, np.integer):
        return int(value)

    if isinstance(value, np.floating):
        return float(value)

    if isinstance(value, np.bool_):
        return bool(value)

    return value


def clean_dict(data):
    return {
        key: clean_value(value)
        for key, value in data.items()
    }


def normalize_location(value):
    return str(value).strip().casefold()


# ============================================================
# GET MAIN LOCATION
# ============================================================

def get_location_row(location_name):

    if live_weather_df is None:
        return None

    if "location" not in live_weather_df.columns:
        return None

    wanted = normalize_location(location_name)

    matches = live_weather_df[
        live_weather_df["location"]
        .astype(str)
        .str.strip()
        .str.casefold()
        == wanted
    ]

    if matches.empty:
        return None

    return matches.iloc[0]


# ============================================================
# CREATE MAIN LOCATION POINT
# ============================================================

def make_point_from_location(location_name):

    row = get_location_row(location_name)

    if row is None:
        return None

    return {
        "name": str(row["location"]),
        "location": str(row["location"]),
        "latitude": float(row["latitude"]),
        "longitude": float(row["longitude"])
    }


# ============================================================
# GET ONLY LOCAL AREAS FOR SELECTED MAIN LOCATION
# ============================================================

def get_local_points_for_location(main_location):

    if local_weather_df is None:
        return []

    required_columns = [
        "main_location",
        "local_area",
        "latitude",
        "longitude"
    ]

    for column in required_columns:
        if column not in local_weather_df.columns:
            print(
                f"Missing local weather column: {column}"
            )
            return []

    wanted = normalize_location(main_location)

    matches = local_weather_df[
        local_weather_df["main_location"]
        .astype(str)
        .str.strip()
        .str.casefold()
        == wanted
    ].copy()

    if matches.empty:
        return []

    points = []

    for _, row in matches.iterrows():

        points.append(
            {
                "name": str(row["local_area"]),
                "location": str(row["main_location"]),
                "main_location": str(row["main_location"]),
                "local_area": str(row["local_area"]),
                "latitude": float(row["latitude"]),
                "longitude": float(row["longitude"])
            }
        )

    return points


# ============================================================
# IMPORTANT:
# GRID NOW USES ONLY REAL LOCAL AREAS
# FROM live_local_weather.csv
#
# NO MORE 25-POINT GENERATED GRID
# ============================================================

def build_grid_points(main_location):

    return get_local_points_for_location(
        main_location
    )


# ============================================================
# WARNING MESSAGE
# ============================================================

# ============================================================
# WARNING MESSAGE
# ============================================================
def create_warning(level):
    level = str(level).upper()

    if level == "HIGH":
        return (
            "Severe-weather conditions detected. "
            "Early warning recommended."
        )

    if level == "MODERATE":
        return (
            "Moderate weather risk detected. "
            "Continue monitoring conditions."
        )

    return (
        "Weather conditions are currently "
        "within normal range."
    )


# ============================================================
# EXPLAINABLE AI - RISK FACTOR ANALYSIS
# ============================================================
def generate_risk_explanation(live, risk_level):
    """
    Generates a transparent explanation from the
    live weather conditions used by the dashboard.

    This explains the observed weather factors supporting
    the AI risk classification.
    """

    factors = []

    # --------------------------------------------------------
    # Read live weather values safely
    # --------------------------------------------------------
    temperature = float(
        live.get("temperature", 0) or 0
    )

    humidity = float(
        live.get("humidity", 0) or 0
    )

    rainfall = float(
        live.get(
            "rain",
            live.get("precipitation", 0)
        ) or 0
    )

    cloud_cover = float(
        live.get("cloud_cover", 0) or 0
    )

    wind_speed = float(
        live.get("wind_speed", 0) or 0
    )

    wind_gust = float(
        live.get("wind_gust", 0) or 0
    )

    pressure = float(
        live.get("pressure", 0) or 0
    )

    weather_code = int(
        live.get("weather_code", 0) or 0
    )

    # --------------------------------------------------------
    # Humidity
    # --------------------------------------------------------
    if humidity >= 85:
        factors.append({
            "factor": "High Humidity",
            "value": f"{humidity:.1f}%",
            "impact": "High",
            "reason":
                "High atmospheric moisture can support "
                "severe-weather development."
        })

    elif humidity >= 70:
        factors.append({
            "factor": "Elevated Humidity",
            "value": f"{humidity:.1f}%",
            "impact": "Moderate",
            "reason":
                "Elevated moisture indicates increased "
                "atmospheric instability."
        })

    # --------------------------------------------------------
    # Cloud cover
    # --------------------------------------------------------
    if cloud_cover >= 80:
        factors.append({
            "factor": "High Cloud Cover",
            "value": f"{cloud_cover:.1f}%",
            "impact": "High",
            "reason":
                "Extensive cloud coverage indicates "
                "significant atmospheric activity."
        })

    elif cloud_cover >= 50:
        factors.append({
            "factor": "Moderate Cloud Cover",
            "value": f"{cloud_cover:.1f}%",
            "impact": "Moderate",
            "reason":
                "Cloud development indicates changing "
                "atmospheric conditions."
        })

    # --------------------------------------------------------
    # Rainfall
    # --------------------------------------------------------
    if rainfall >= 5:
        factors.append({
            "factor": "Heavy Rainfall",
            "value": f"{rainfall:.2f} mm",
            "impact": "High",
            "reason":
                "Heavy precipitation increases the "
                "potential for severe local weather."
        })

    elif rainfall > 0:
        factors.append({
            "factor": "Rainfall Detected",
            "value": f"{rainfall:.2f} mm",
            "impact": "Moderate",
            "reason":
                "Precipitation indicates active weather "
                "conditions at the location."
        })

    # --------------------------------------------------------
    # Wind
    # --------------------------------------------------------
    if wind_gust >= 50:
        factors.append({
            "factor": "Very Strong Wind Gusts",
            "value": f"{wind_gust:.1f} km/h",
            "impact": "High",
            "reason":
                "Strong gusts can indicate potentially "
                "hazardous weather conditions."
        })

    elif wind_gust >= 30:
        factors.append({
            "factor": "Strong Wind Gusts",
            "value": f"{wind_gust:.1f} km/h",
            "impact": "Moderate",
            "reason":
                "Increasing wind gusts can accompany "
                "developing severe weather."
        })

    elif wind_speed >= 20:
        factors.append({
            "factor": "Elevated Wind Speed",
            "value": f"{wind_speed:.1f} km/h",
            "impact": "Moderate",
            "reason":
                "Elevated wind speeds indicate increased "
                "atmospheric activity."
        })

    # --------------------------------------------------------
    # Pressure
    # --------------------------------------------------------
    if pressure < 1000:
        factors.append({
            "factor": "Low Atmospheric Pressure",
            "value": f"{pressure:.1f} hPa",
            "impact": "Moderate",
            "reason":
                "Lower pressure can be associated with "
                "unstable atmospheric conditions."
        })

    # --------------------------------------------------------
    # Weather code
    # --------------------------------------------------------
    if weather_code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        factors.append({
            "factor": "Active Precipitation Condition",
            "value": f"Weather code {weather_code}",
            "impact": "Moderate",
            "reason":
                "The observed weather condition indicates "
                "rain or precipitation activity."
        })

    # --------------------------------------------------------
    # If no strong individual factor was found
    # --------------------------------------------------------
    if not factors:
        factors.append({
            "factor": "Stable Weather Conditions",
            "value": "No major threshold exceeded",
            "impact": "Low",
            "reason":
                "Current observed weather conditions do not "
                "show strong warning indicators."
        })

    # --------------------------------------------------------
    # Keep the most useful factors first
    # --------------------------------------------------------
    impact_order = {
        "High": 0,
        "Moderate": 1,
        "Low": 2
    }

    factors.sort(
        key=lambda item:
        impact_order.get(
            item["impact"],
            3
        )
    )

    # Maximum 5 factors for dashboard
    factors = factors[:5]

    # --------------------------------------------------------
    # Overall explanation
    # --------------------------------------------------------
    if risk_level == "HIGH":
        summary = (
            "The AI has identified a high-risk weather "
            "condition. The observed atmospheric factors "
            "support the need for an early warning."
        )

    elif risk_level == "MODERATE":
        summary = (
            "The AI has identified moderate weather risk. "
            "Current atmospheric conditions should be "
            "monitored for further development."
        )

    else:
        summary = (
            "The AI has identified relatively low weather "
            "risk based on the current observed conditions."
        )

    return {
        "summary": summary,
        "factors": factors
    }


# ============================================================
# 7. LOAD AI MODEL
# ============================================================

try:

    if MODEL_FILE.exists():

        loaded_model = joblib.load(
            MODEL_FILE
        )

        if isinstance(
            loaded_model,
            dict
        ):

            model = loaded_model.get(
                "model"
            )

            features = loaded_model.get(
                "features",
                []
            )

        else:

            model = loaded_model

        print(
            "AI model loaded successfully"
        )

        print(
            "MODEL TYPE:",
            type(model)
        )

        print(
            "FEATURES:",
            features
        )

    else:

        print(
            "WARNING: Model file not found:"
        )

        print(
            MODEL_FILE
        )

except Exception as e:

    print(
        "ERROR loading AI model:",
        str(e)
    )


# ============================================================
# 8. LOAD HISTORICAL WEATHER DATA
# ============================================================

try:

    if WEATHER_FILE.exists():

        weather_df = pd.read_csv(
            WEATHER_FILE
        )

        print(
            f"Weather data loaded: "
            f"{len(weather_df)} rows"
        )

    else:

        print(
            "WARNING: Historical weather "
            "file not found:",
            WEATHER_FILE
        )

except Exception as e:

    print(
        "ERROR loading historical weather:",
        str(e)
    )


# ============================================================
# 9. LOAD MAIN LOCATION DATA
# ============================================================

try:

    if LIVE_WEATHER_FILE.exists():

        live_weather_df = pd.read_csv(
            LIVE_WEATHER_FILE
        )

        print(
            f"Live weather data loaded: "
            f"{len(live_weather_df)} locations"
        )

        if "location" in live_weather_df.columns:

            print(
                "LIVE LOCATIONS:",
                live_weather_df[
                    "location"
                ].tolist()
            )

    else:

        print(
            "WARNING: Live weather file "
            "not found:",
            LIVE_WEATHER_FILE
        )

except Exception as e:

    print(
        "ERROR loading live weather:",
        str(e)
    )


# ============================================================
# 10. LOAD HYPER-LOCAL WEATHER DATA
# ============================================================

try:

    print(
        "Loading hyper-local weather file..."
    )

    print(
        "File path:",
        LOCAL_WEATHER_FILE
    )

    print(
        "File exists:",
        LOCAL_WEATHER_FILE.exists()
    )

    if LOCAL_WEATHER_FILE.exists():

        local_weather_df = pd.read_csv(
            LOCAL_WEATHER_FILE
        )

        print(
            "Hyper-local weather data "
            "loaded successfully:",
            len(local_weather_df),
            "rows"
        )

        print(
            "Hyper-local columns:",
            local_weather_df.columns.tolist()
        )

        if "main_location" in local_weather_df.columns:

            print(
                "MAIN LOCATIONS:",
                local_weather_df[
                    "main_location"
                ].unique().tolist()
            )

    else:

        print(
            "WARNING: Hyper-local weather "
            "file not found:",
            LOCAL_WEATHER_FILE
        )

except Exception as e:

    print(
        "ERROR loading hyper-local weather:",
        str(e)
    )


# ============================================================
# 11. LOAD ORIGINAL GRID DATA
#
# IMPORTANT:
# This file is kept for compatibility only.
# It is NOT used for the dynamic hyper-local
# grid/risk map anymore.
# ============================================================

try:

    if GRID_FILE.exists():

        grid_df = pd.read_csv(
            GRID_FILE
        )

        print(
            f"Original grid data loaded: "
            f"{len(grid_df)} points"
        )

    else:

        print(
            "WARNING: Original grid file "
            "not found:",
            GRID_FILE
        )

except Exception as e:

    print(
        "ERROR loading grid:",
        str(e)
    )


# ============================================================
# 12. HOME PAGE
# ============================================================

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )

# ============================================================
# 13. HEALTH CHECK
# ============================================================

@app.get("/api/health")
def health():

    return {
        "status": "healthy",

        "model_loaded":
            model is not None,

        "weather_data":
            weather_df is not None,

        "live_weather_data":
            live_weather_df is not None,

        "grid_data":
            grid_df is not None,

        "hyperlocal_weather_data":
            local_weather_df is not None,

        "live_locations":
            (
                len(live_weather_df)
                if live_weather_df is not None
                else 0
            ),

        "local_areas":
            (
                len(local_weather_df)
                if local_weather_df is not None
                else 0
            ),

        "current_location":
            CURRENT_LOCATION
    }


# ============================================================
# 14. CURRENT WEATHER
# ============================================================

@app.get("/api/weather")
def get_weather(
    location: str = "Hyderabad"
):

    global CURRENT_LOCATION

    CURRENT_LOCATION = location

    if model is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "AI model is not loaded"
            }
        )

    point = make_point_from_location(
        location
    )

    if point is None:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"Location '{location}' "
                    "not found"
            }
        )

    try:

        live = get_live_points(
            [point],
            model=model,
            features=features,
            include_risk=True
        )[0]

        weather = {

            "timestamp":
                live.get("timestamp"),

            "temperature":
                float(
                    live.get(
                        "temperature",
                        0
                    )
                ),

            "humidity":
                float(
                    live.get(
                        "humidity",
                        0
                    )
                ),

            "rainfall":
                float(
                    live.get(
                        "precipitation",
                        0
                    )
                ),

            "wind_speed":
                float(
                    live.get(
                        "wind_speed",
                        0
                    )
                ),

            "wind_gust":
                float(
                    live.get(
                        "wind_gust",
                        0
                    )
                ),

            "cloud_cover":
                float(
                    live.get(
                        "cloud_cover",
                        0
                    )
                ),

            "pressure":
                float(
                    live.get(
                        "pressure",
                        0
                    )
                ),

            "weather_code":
                int(
                    live.get(
                        "weather_code",
                        0
                    )
                )
        }

        return {
            "location":
                location,

            "latitude":
                point["latitude"],

            "longitude":
                point["longitude"],

            "weather":
                weather,

            "source":
                "Open-Meteo"
        }

    except Exception as e:

        print(
            "Live weather error:",
            str(e)
        )

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live weather source "
                    f"unavailable: {str(e)}"
            }
        )


# ============================================================
# 15. ALL MAIN LOCATIONS
# ============================================================

@app.get("/api/live-weather")
def get_live_weather():

    if live_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Live weather data "
                    "not loaded"
            }
        )

    locations = []

    for _, row in live_weather_df.iterrows():

        locations.append(
            {
                "location":
                    str(row["location"]),

                "latitude":
                    float(row["latitude"]),

                "longitude":
                    float(row["longitude"])
            }
        )

    return {
        "count":
            len(locations),

        "locations":
            locations
    }


# ============================================================
# 16. LIVE WEATHER FOR ONE MAIN LOCATION
# ============================================================

@app.get(
    "/api/live-weather/{location_name}"
)
def get_one_live_location(
    location_name: str
):

    global CURRENT_LOCATION

    CURRENT_LOCATION = location_name

    point = make_point_from_location(
        location_name
    )

    if point is None:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"Location '{location_name}' "
                    "not found"
            }
        )

    try:

        live = get_live_points(
            [point],
            model=model,
            features=features,
            include_risk=True
        )[0]

        return live

    except Exception as e:

        print(
            "Single live location error:",
            str(e)
        )

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live weather source "
                    f"unavailable: {str(e)}"
            }
        )


# ============================================================
# 17. HYPER-LOCAL WEATHER FOR SELECTED LOCATION
#
# ONLY THE SELECTED MAIN LOCATION'S LOCAL AREAS
# ============================================================

@app.get(
    "/api/local-weather/{main_location}"
)
def get_location_local_weather(
    main_location: str
):

    global CURRENT_LOCATION

    CURRENT_LOCATION = main_location

    if local_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather "
                    "data is not loaded"
            }
        )

    points = get_local_points_for_location(
        main_location
    )

    if not points:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"No local areas found "
                    f"for {main_location}"
            }
        )

    try:

        live = get_live_points(
            points,
            model=model,
            features=features,
            include_risk=True
        )

        return {
            "main_location":
                main_location,

            "count":
                len(live),

            "areas":
                live,

            "source":
                "Open-Meteo + InnovateX AI model"
        }

    except Exception as e:

        print(
            "Live local weather error:",
            str(e)
        )

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live local weather "
                    f"source unavailable: {str(e)}"
            }
        )


# ============================================================
# 18. COMPATIBILITY ENDPOINT
# ============================================================

@app.get(
    "/api/local-areas/{main_location}"
)
def get_local_areas(
    main_location: str
):

    return get_location_local_weather(
        main_location
    )


# ============================================================
# 19. ALL LOCAL AREAS
# ============================================================

@app.get("/api/local-weather")
def get_all_local_weather():

    if local_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather "
                    "data is not loaded"
            }
        )

    points = []

    for _, row in local_weather_df.iterrows():

        points.append(
            {
                "name":
                    str(row["local_area"]),

                "location":
                    str(row["main_location"]),

                "main_location":
                    str(row["main_location"]),

                "local_area":
                    str(row["local_area"]),

                "latitude":
                    float(row["latitude"]),

                "longitude":
                    float(row["longitude"])
            }
        )

    try:

        live = get_live_points(
            points,
            model=model,
            features=features,
            include_risk=True
        )

        return {
            "count":
                len(live),

            "areas":
                live,

            "source":
                "Open-Meteo + InnovateX AI model"
        }

    except Exception as e:

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live weather source "
                    f"unavailable: {str(e)}"
            }
        )


# ============================================================
# 20. AI PREDICTION FOR SELECTED LOCATION
# ============================================================
# ============================================================
# 20. AI PREDICTION + EXPLAINABLE AI
# ============================================================
@app.get("/api/predict")
def predict_weather(
    location: str = "Hyderabad"
):

    global CURRENT_LOCATION

    CURRENT_LOCATION = location

    # --------------------------------------------------------
    # Check AI model
    # --------------------------------------------------------
    if model is None:
        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "AI model is not loaded"
            }
        )

    # --------------------------------------------------------
    # Get selected location
    # --------------------------------------------------------
    point = make_point_from_location(
        location
    )

    if point is None:
        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"Location '{location}' "
                    "not found"
            }
        )

    try:

        # ----------------------------------------------------
        # Get live weather + AI prediction
        # ----------------------------------------------------
        live = get_live_points(
            [point],
            model=model,
            features=features,
            include_risk=True
        )[0]

        # ----------------------------------------------------
        # Risk probability
        # ----------------------------------------------------
        probability = float(
            live.get(
                "risk_probability",
                0
            )
        )

        # ----------------------------------------------------
        # Risk level
        # ----------------------------------------------------
        level = str(
            live.get(
                "risk_level",
                "LOW"
            )
        ).upper()

        # ----------------------------------------------------
        # Generate Explainable AI information
        # ----------------------------------------------------
        explanation = generate_risk_explanation(
            live,
            level
        )

        # ----------------------------------------------------
        # Return prediction + explanation
        # ----------------------------------------------------
        return {

            "location":
                location,

            "prediction":
                clean_value(
                    live.get(
                        "prediction",
                        0
                    )
                ),

            "risk_probability":
                round(
                    probability,
                    2
                ),

            "probability":
                round(
                    probability,
                    2
                ),

            "risk_level":
                level,

            "riskLevel":
                level,

            "warning":
                create_warning(level),

            # =================================================
            # EXPLAINABLE AI
            # =================================================
            "explanation":
                explanation,

            "risk_factors":
                explanation["factors"],

            "explanation_summary":
                explanation["summary"],

            # =================================================
            # CURRENT WEATHER VALUES
            # =================================================
            "weather":

                {
                    "temperature":
                        float(
                            live.get(
                                "temperature",
                                0
                            ) or 0
                        ),

                    "humidity":
                        float(
                            live.get(
                                "humidity",
                                0
                            ) or 0
                        ),

                    "rainfall":
                        float(
                            live.get(
                                "rain",
                                live.get(
                                    "precipitation",
                                    0
                                )
                            ) or 0
                        ),

                    "wind_speed":
                        float(
                            live.get(
                                "wind_speed",
                                0
                            ) or 0
                        ),

                    "wind_gust":
                        float(
                            live.get(
                                "wind_gust",
                                0
                            ) or 0
                        ),

                    "cloud_cover":
                        float(
                            live.get(
                                "cloud_cover",
                                0
                            ) or 0
                        ),

                    "pressure":
                        float(
                            live.get(
                                "pressure",
                                0
                            ) or 0
                        ),

                    "weather_code":
                        int(
                            live.get(
                                "weather_code",
                                0
                            ) or 0
                        )
                },

            "timestamp":
                live.get(
                    "timestamp"
                ),

            "source":
                "Open-Meteo + InnovateX AI model"
        }

    except Exception as e:

        print(
            "Live prediction error:",
            str(e)
        )

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live prediction "
                    f"failed: {str(e)}"
            }
        )
#=======================================
# 21. HYPER-LOCAL RISK GRID
#
# IMPORTANT CHANGE:
#
# OLD:
#     Generated 25 points around Hyderabad/main city.
#
# NEW:
#     Uses ONLY the actual local areas from
#     live_local_weather.csv for the selected location.
#
# Example:
#
# Hyderabad  -> Hyderabad local areas only
# Warangal   -> Warangal local areas only
# Vijayawada -> Vijayawada local areas only
# ============================================================

@app.get("/api/grid")
def get_grid(
    location: str = None
):

    global CURRENT_LOCATION

    # If frontend sends location, use it.
    # Otherwise use the most recently selected location.
    selected_location = (
        location
        if location
        else CURRENT_LOCATION
    )

    CURRENT_LOCATION = selected_location

    if model is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "AI model is not loaded"
            }
        )

    if local_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather "
                    "data is not loaded"
            }
        )

    # ========================================================
    # GET ONLY SELECTED LOCATION'S LOCAL AREAS
    # ========================================================

    points = get_local_points_for_location(
        selected_location
    )

    if not points:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"No local areas found "
                    f"for {selected_location}"
            }
        )

    try:

        # ====================================================
        # GET LIVE WEATHER + AI RISK FOR THESE POINTS ONLY
        # ====================================================

        live = get_live_points(
            points,
            model=model,
            features=features,
            include_risk=True
        )

        grid_points = []

        for p in live:

            grid_points.append(
                {
                    "name":
                        p.get(
                            "local_area",
                            p.get(
                                "name",
                                ""
                            )
                        ),

                    "local_area":
                        p.get(
                            "local_area",
                            p.get(
                                "name",
                                ""
                            )
                        ),

                    "location":
                        selected_location,

                    "main_location":
                        selected_location,

                    "latitude":
                        float(
                            p.get(
                                "latitude",
                                0
                            )
                        ),

                    "longitude":
                        float(
                            p.get(
                                "longitude",
                                0
                            )
                        ),

                    "risk_probability":
                        float(
                            p.get(
                                "risk_probability",
                                0
                            )
                        ),

                    "risk_level":
                        str(
                            p.get(
                                "risk_level",
                                "LOW"
                            )
                        ).upper(),

                    "temperature":
                        float(
                            p.get(
                                "temperature",
                                0
                            )
                        ),

                    "humidity":
                        float(
                            p.get(
                                "humidity",
                                0
                            )
                        ),

                    "rain":
                        float(
                            p.get(
                                "rain",
                                p.get(
                                    "precipitation",
                                    0
                                )
                            )
                        ),

                    "wind_speed":
                        float(
                            p.get(
                                "wind_speed",
                                0
                            )
                        ),

                    "wind_gust":
                        float(
                            p.get(
                                "wind_gust",
                                0
                            )
                        ),

                    "timestamp":
                        p.get(
                            "timestamp"
                        )
                }
            )

        return {

            "location":
                selected_location,

            "main_location":
                selected_location,

            "count":
                len(grid_points),

            "grid_points":
                grid_points,

            "source":
                "Live local areas + Open-Meteo + InnovateX AI model"
        }

    except Exception as e:

        print(
            "Live local risk grid error:",
            str(e)
        )

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Live local risk "
                    f"weather unavailable: {str(e)}"
            }
        )


# ============================================================
# 22. HYPER-LOCAL RISK MAP
#
# Uses EXACTLY THE SAME LOCAL POINTS AS /api/grid
#
# This endpoint is included because your frontend may
# specifically call /api/risk-map.
# ============================================================

@app.get(
    "/api/risk-map"
)
def get_risk_map(
    location: str = None
):

    return get_grid(
        location
    )


# ============================================================
# 23. RISK API
# ============================================================

@app.get("/api/risk")
def get_risk(
    location: str = None
):

    selected_location = (
        location
        if location
        else CURRENT_LOCATION
    )

    try:

        response = get_grid(
            selected_location
        )

        if isinstance(
            response,
            JSONResponse
        ):
            return response

        points = response.get(
            "grid_points",
            []
        )

        if not points:

            return JSONResponse(
                status_code=500,
                content={
                    "error":
                        "No local risk data available"
                }
            )

        max_risk = max(
            float(
                p.get(
                    "risk_probability",
                    0
                )
            )
            for p in points
        )

        if max_risk >= 70:

            level = "HIGH"

        elif max_risk >= 40:

            level = "MODERATE"

        else:

            level = "LOW"

        return {

            "location":
                selected_location,

            "risk_probability":
                round(
                    max_risk,
                    2
                ),

            "risk_level":
                level,

            "warning":
                create_warning(level),

            "local_points":
                len(points),

            "source":
                "Live local areas + InnovateX AI model"
        }

    except Exception as e:

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Risk calculation "
                    f"failed: {str(e)}"
            }
        )


# ============================================================
# 24. SUMMARY
# ============================================================

@app.get("/api/summary")
def get_summary(
    location: str = "Hyderabad"
):

    try:

        weather_response = get_weather(
            location
        )

        if isinstance(
            weather_response,
            JSONResponse
        ):
            return weather_response

        grid_response = get_grid(
            location
        )

        if isinstance(
            grid_response,
            JSONResponse
        ):
            return grid_response

        points = grid_response.get(
            "grid_points",
            []
        )

        if not points:

            return JSONResponse(
                status_code=500,
                content={
                    "error":
                        "No local points available"
                }
            )

        probabilities = [
            float(
                p.get(
                    "risk_probability",
                    0
                )
            )
            for p in points
        ]

        max_risk = max(
            probabilities
        )

        high_points = sum(
            1
            for p in points
            if str(
                p.get(
                    "risk_level",
                    ""
                )
            ).upper()
            == "HIGH"
        )

        moderate_points = sum(
            1
            for p in points
            if str(
                p.get(
                    "risk_level",
                    ""
                )
            ).upper()
            == "MODERATE"
        )

        low_points = sum(
            1
            for p in points
            if str(
                p.get(
                    "risk_level",
                    ""
                )
            ).upper()
            == "LOW"
        )

        if max_risk >= 70:

            level = "HIGH"

        elif max_risk >= 40:

            level = "MODERATE"

        else:

            level = "LOW"

        weather = weather_response[
            "weather"
        ]

        return {

            "location":
                location,

            "observation_time":
                weather.get(
                    "timestamp"
                ),

            "risk_probability":
                round(
                    max_risk,
                    2
                ),

            "risk_level":
                level,

            "local_points":
                len(points),

            "grid_points":
                len(points),

            "high_risk_points":
                high_points,

            "moderate_risk_points":
                moderate_points,

            "low_risk_points":
                low_points,

            "temperature":
                weather.get(
                    "temperature"
                ),

            "humidity":
                weather.get(
                    "humidity"
                ),

            "rainfall":
                weather.get(
                    "rainfall"
                ),

            "wind_speed":
                weather.get(
                    "wind_speed"
                ),

            "wind_gust":
                weather.get(
                    "wind_gust"
                ),

            "cloud_cover":
                weather.get(
                    "cloud_cover"
                ),

            "pressure":
                weather.get(
                    "pressure"
                )
        }

    except Exception as e:

        return JSONResponse(
            status_code=502,
            content={
                "error":
                    f"Summary failed: {str(e)}"
            }
        )


# ============================================================
# 25. PROJECT INFORMATION
# ============================================================

@app.get("/api/info")
def get_info():

    locations = []

    if live_weather_df is not None:

        locations = (
            live_weather_df[
                "location"
            ]
            .astype(str)
            .tolist()
        )

    return {

        "project":
            "AI-Driven Hyper-Local "
            "Early Warning System",

        "problem_statement":
            "SIH26077",

        "team":
            "InnovateX",

        "model":
            "Random Forest",

        "model_status":
            (
                "Loaded"
                if model is not None
                else "Not Loaded"
            ),

        "live_locations":
            locations,

        "live_location_count":
            len(locations),

        "hyperlocal_area_count":
            (
                len(local_weather_df)
                if local_weather_df is not None
                else 0
            ),

        "current_location":
            CURRENT_LOCATION
    }


# ============================================================
# 26. STARTUP INFORMATION
# ============================================================

print()

print("=" * 60)

print(
    "InnovateX SIH26077 Dashboard"
)

print("=" * 60)

print(
    "Project : "
    "AI-Driven Hyper-Local Early Warning System"
)

print(
    "Live locations:",
    (
        len(live_weather_df)
        if live_weather_df is not None
        else 0
    )
)

if live_weather_df is not None:

    print(
        "Locations:",
        live_weather_df[
            "location"
        ].tolist()
    )

print(
    "Hyper-local areas:",
    (
        len(local_weather_df)
        if local_weather_df is not None
        else 0
    )
)

print(
    "Original grid points:",
    (
        len(grid_df)
        if grid_df is not None
        else 0
    )
)

print(
    "IMPORTANT: Dynamic grid now uses "
    "ONLY selected location's local areas."
)

print("=" * 60)