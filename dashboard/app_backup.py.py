from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

import pandas as pd
import numpy as np
import joblib

from pathlib import Path


# ============================================================
# SIH26077 - AI-DRIVEN HYPER-LOCAL EARLY WARNING SYSTEM
# Team: InnovateX
# ============================================================


# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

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
LOCAL_WEATHER_FILE = BASE_DIR / "data" / "raw" / "live_local_weather.csv"

# ------------------------------------------------------------
# 2. FASTAPI APPLICATION
# ------------------------------------------------------------

app = FastAPI(
    title="SIH26077 Weather Warning System",
    description=(
        "AI-driven hyper-local severe weather "
        "nowcasting prototype"
    ),
    version="1.0"
)


# ------------------------------------------------------------
# 3. STATIC FILES
# ------------------------------------------------------------

STATIC_DIR = (
    BASE_DIR
    / "dashboard"
    / "static"
)

app.mount(
    "/static",
    StaticFiles(
        directory=str(STATIC_DIR)
    ),
    name="static"
)


# ------------------------------------------------------------
# 4. HTML TEMPLATES
# ------------------------------------------------------------

templates = Jinja2Templates(
    directory=str(TEMPLATE_DIR)
)

@app.get("/api/local-areas/{main_location}")
def get_local_areas(main_location: str):
    try:
        if not LOCAL_WEATHER_FILE.exists():
            return JSONResponse(
                status_code=404,
                content={"error": "live_local_weather.csv not found"}
            )

        df = pd.read_csv(LOCAL_WEATHER_FILE)

        result = df[
            df["main_location"].astype(str).str.lower()
            == main_location.lower()
        ].copy()

        if result.empty:
            return JSONResponse(
                status_code=404,
                content={"error": f"No local weather data found for {main_location}"}
            )

        result = result.replace({np.nan: None})

        return result.to_dict(orient="records")

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )


# ------------------------------------------------------------
# 5. GLOBAL DATA
# ------------------------------------------------------------

model = None
features = []

weather_df = None
live_weather_df = None
local_weather_df = None
grid_df = None


# ------------------------------------------------------------
# 6. LOAD AI MODEL
# ------------------------------------------------------------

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
            "AI model loaded successfully!"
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

        print(MODEL_FILE)

except Exception as e:

    print(
        "ERROR loading model:"
    )

    print(e)


# ------------------------------------------------------------
# 7. LOAD HISTORICAL WEATHER DATA
# ------------------------------------------------------------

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
            "WARNING: Weather file not found:"
        )

        print(WEATHER_FILE)

except Exception as e:

    print(
        "ERROR loading weather data:"
    )

    print(e)


# ------------------------------------------------------------
# 8. LOAD LIVE WEATHER DATA
# ------------------------------------------------------------

try:

    if LIVE_WEATHER_FILE.exists():

        live_weather_df = pd.read_csv(
            LIVE_WEATHER_FILE
        )

        print(
            f"Live weather data loaded: "
            f"{len(live_weather_df)} locations"
        )

        print(
            "LIVE LOCATIONS:",
            live_weather_df["location"].tolist()
        )

    else:

        print(
            "WARNING: Live weather file not found:"
        )

        print(LIVE_WEATHER_FILE)

except Exception as e:

    print(
        "ERROR loading live weather data:"
    )

    print(e)
    # ------------------------------------------------------------
# 9. LOAD HYPER-LOCAL LIVE WEATHER
# ------------------------------------------------------------

try:

    if LOCAL_WEATHER_FILE.exists():

        local_weather_df = pd.read_csv(
            LOCAL_WEATHER_FILE
        )

        print(
            f"Hyper-local weather data loaded: "
            f"{len(local_weather_df)} areas"
        )

        print(
            "MAIN LOCATIONS:",
            local_weather_df[
                "main_location"
            ].unique().tolist()
        )

    else:

        print(
            "WARNING: Hyper-local weather file not found:"
        )

        print(LOCAL_WEATHER_FILE)

except Exception as e:

    print(
        "ERROR loading hyper-local weather data:"
    )

    print(e)


# ------------------------------------------------------------
# 9. LOAD HYPER-LOCAL GRID
# ------------------------------------------------------------

try:

    if GRID_FILE.exists():

        grid_df = pd.read_csv(
            GRID_FILE
        )

        print(
            f"Grid data loaded: "
            f"{len(grid_df)} points"
        )

    else:

        print(
            "WARNING: Grid file not found:"
        )

        print(GRID_FILE)

except Exception as e:

    print(
        "ERROR loading grid data:"
    )

    print(e)


# ------------------------------------------------------------
# 10. HELPER FUNCTION
# ------------------------------------------------------------

def clean_value(value):

    if pd.isna(value):
        return None

    if isinstance(
        value,
        np.integer
    ):
        return int(value)

    if isinstance(
        value,
        np.floating
    ):
        return float(value)

    if isinstance(
        value,
        np.bool_
    ):
        return bool(value)

    return value


# ------------------------------------------------------------
# 11. CLEAN DICTIONARY
# ------------------------------------------------------------

def clean_dict(data):

    return {
        key: clean_value(value)
        for key, value in data.items()
    }


# ------------------------------------------------------------
# 12. HOME PAGE
# ------------------------------------------------------------

@app.get(
    "/",
    response_class=HTMLResponse
)
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ------------------------------------------------------------
# 13. HEALTH CHECK
# ------------------------------------------------------------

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

    "live_locations":
        (
            len(live_weather_df)
            if live_weather_df is not None
            else 0
        ),

    "local_weather_data":
        local_weather_df is not None,

    "local_areas":
        (
            len(local_weather_df)
            if local_weather_df is not None
            else 0
        )
}
# ============================================================
# 14. ORIGINAL HISTORICAL WEATHER API
# ============================================================

@app.get("/api/weather")
def get_weather():

    if weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Weather data not loaded"
            }
        )

    if len(weather_df) == 0:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Weather dataset is empty"
            }
        )

    latest = weather_df.iloc[-1]

    weather = {

        "timestamp":
            str(latest["timestamp"]),

        "temperature":
            float(
                latest["temperature_2m"]
            ),

        "humidity":
            float(
                latest[
                    "relative_humidity_2m"
                ]
            ),

        "rainfall":
            float(
                latest["precipitation"]
            ),

        "wind_speed":
            float(
                latest["wind_speed_10m"]
            ),

        "wind_gust":
            float(
                latest["wind_gusts_10m"]
            ),

        "cloud_cover":
            float(
                latest["cloud_cover"]
            ),

        "pressure":
            float(
                latest["surface_pressure"]
            ),

        "weather_code":
            int(
                latest["weather_code"]
            )
    }

    return {

        "location":
            "Hyderabad",

        "latitude":
            17.385,

        "longitude":
            78.4867,

        "weather":
            weather
    }


# ============================================================
# 15. NEW LIVE WEATHER API
# ============================================================

@app.get("/api/live-weather")
def get_live_weather():

    if live_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Live weather data not loaded"
            }
        )

    if len(live_weather_df) == 0:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Live weather dataset is empty"
            }
        )

    locations = []

    for _, row in live_weather_df.iterrows():

        location_data = {

            "location":
                str(row["location"]),

            "latitude":
                float(row["latitude"]),

            "longitude":
                float(row["longitude"]),

            "timestamp":
                str(row["timestamp"]),

            "temperature":
                float(
                    row["temperature_2m"]
                ),

            "humidity":
                float(
                    row[
                        "relative_humidity_2m"
                    ]
                ),

            "pressure":
                float(
                    row["surface_pressure"]
                ),

            "precipitation":
                float(
                    row["precipitation"]
                ),

            "rain":
                float(
                    row["rain"]
                ),

            "cloud_cover":
                float(
                    row["cloud_cover"]
                ),

            "wind_speed":
                float(
                    row["wind_speed_10m"]
                ),

            "wind_direction":
                float(
                    row["wind_direction_10m"]
                ),

            "wind_gust":
                float(
                    row["wind_gusts_10m"]
                ),

            "vapour_pressure_deficit":
                float(
                    row[
                        "vapour_pressure_deficit"
                    ]
                ),

            "weather_code":
                int(
                    row["weather_code"]
                )
        }

        locations.append(
            location_data
        )

    return {

        "count":
            len(locations),

        "locations":
            locations
    }


# ============================================================
# 16. LIVE WEATHER FOR ONE LOCATION
# ============================================================

@app.get("/api/live-weather/{location_name}")
def get_one_live_location(
    location_name: str
):

    if live_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Live weather data not loaded"
            }
        )

    matches = live_weather_df[
        live_weather_df["location"]
        .str.lower()
        ==
        location_name.lower()
    ]

    if len(matches) == 0:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"Location '{location_name}' "
                    "not found"
            }
        )

    row = matches.iloc[0]

    return {

        "location":
            str(row["location"]),

        "latitude":
            float(row["latitude"]),

        "longitude":
            float(row["longitude"]),

        "timestamp":
            str(row["timestamp"]),

        "temperature":
            float(row["temperature_2m"]),

        "humidity":
            float(
                row["relative_humidity_2m"]
            ),

        "pressure":
            float(
                row["surface_pressure"]
            ),

        "precipitation":
            float(
                row["precipitation"]
            ),

        "rain":
            float(row["rain"]),

        "cloud_cover":
            float(row["cloud_cover"]),

        "wind_speed":
            float(
                row["wind_speed_10m"]
            ),

        "wind_direction":
            float(
                row["wind_direction_10m"]
            ),

        "wind_gust":
            float(
                row["wind_gusts_10m"]
            ),

        "vapour_pressure_deficit":
            float(
                row[
                    "vapour_pressure_deficit"
                ]
            ),

        "weather_code":
            int(row["weather_code"])
    }
# ============================================================
# 17. HYPER-LOCAL WEATHER FOR ALL 40 AREAS
# ============================================================

@app.get("/api/local-weather")
def get_local_weather():

    if local_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather data not loaded"
            }
        )

    if len(local_weather_df) == 0:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather dataset is empty"
            }
        )

    areas = []

    for _, row in local_weather_df.iterrows():

        area_data = {

            "main_location":
                str(row["main_location"]),

            "local_area":
                str(row["local_area"]),

            "latitude":
                float(row["latitude"]),

            "longitude":
                float(row["longitude"]),

            "timestamp":
                str(row["timestamp"]),

            "temperature":
                float(row["temperature_2m"]),

            "humidity":
                float(
                    row["relative_humidity_2m"]
                ),

            "pressure":
                float(
                    row["surface_pressure"]
                ),

            "precipitation":
                float(
                    row["precipitation"]
                ),

            "rain":
                float(row["rain"]),

            "cloud_cover":
                float(
                    row["cloud_cover"]
                ),

            "wind_speed":
                float(
                    row["wind_speed_10m"]
                ),

            "wind_direction":
                float(
                    row["wind_direction_10m"]
                ),

            "wind_gust":
                float(
                    row["wind_gusts_10m"]
                ),

            "vapour_pressure_deficit":
                float(
                    row[
                        "vapour_pressure_deficit"
                    ]
                ),

            "weather_code":
                int(row["weather_code"])
        }

        areas.append(area_data)

    return {
        "count": len(areas),
        "areas": areas
    }


# ============================================================
# 18. HYPER-LOCAL WEATHER FOR ONE MAIN LOCATION
# ============================================================

@app.get(
    "/api/local-weather/{main_location}"
)
def get_location_local_weather(
    main_location: str
):

    if local_weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Hyper-local weather data not loaded"
            }
        )

    matches = local_weather_df[
        local_weather_df["main_location"]
        .str.lower()
        ==
        main_location.lower()
    ]

    if len(matches) == 0:

        return JSONResponse(
            status_code=404,
            content={
                "error":
                    f"Main location "
                    f"'{main_location}' not found"
            }
        )

    areas = []

    for _, row in matches.iterrows():

        areas.append({

            "main_location":
                str(row["main_location"]),

            "local_area":
                str(row["local_area"]),

            "latitude":
                float(row["latitude"]),

            "longitude":
                float(row["longitude"]),

            "timestamp":
                str(row["timestamp"]),

            "temperature":
                float(row["temperature_2m"]),

            "humidity":
                float(
                    row["relative_humidity_2m"]
                ),

            "pressure":
                float(
                    row["surface_pressure"]
                ),

            "precipitation":
                float(
                    row["precipitation"]
                ),

            "rain":
                float(row["rain"]),

            "cloud_cover":
                float(
                    row["cloud_cover"]
                ),

            "wind_speed":
                float(
                    row["wind_speed_10m"]
                ),

            "wind_direction":
                float(
                    row["wind_direction_10m"]
                ),

            "wind_gust":
                float(
                    row["wind_gusts_10m"]
                ),

            "vapour_pressure_deficit":
                float(
                    row[
                        "vapour_pressure_deficit"
                    ]
                ),

            "weather_code":
                int(row["weather_code"])
        })

    return {
        "main_location": main_location,
        "count": len(areas),
        "areas": areas
    }


# ============================================================
# 17. AI PREDICTION
# ============================================================

@app.get("/api/predict")
def predict_weather():

    try:

        if model is None:

            return JSONResponse(
                status_code=500,
                content={
                    "error":
                        "AI model is not loaded"
                }
            )

        if weather_df is None:

            return JSONResponse(
                status_code=500,
                content={
                    "error":
                        "Weather data is not available"
                }
            )

        if len(weather_df) == 0:

            return JSONResponse(
                status_code=500,
                content={
                    "error":
                        "Weather dataset is empty"
                }
            )

        df = weather_df.copy()

        df["timestamp"] = pd.to_datetime(
            df["timestamp"]
        )

        df = df.sort_values(
            "timestamp"
        ).reset_index(
            drop=True
        )

        # Time features

        df["hour"] = (
            df["timestamp"].dt.hour
        )

        df["day"] = (
            df["timestamp"].dt.day
        )

        df["month"] = (
            df["timestamp"].dt.month
        )

        df["day_of_week"] = (
            df["timestamp"].dt.dayofweek
        )

        # Cyclic features

        df["hour_sin"] = np.sin(
            2 * np.pi * df["hour"] / 24
        )

        df["hour_cos"] = np.cos(
            2 * np.pi * df["hour"] / 24
        )

        # Change features

        df["temperature_change"] = (
            df["temperature_2m"].diff()
        )

        df["pressure_change"] = (
            df["surface_pressure"].diff()
        )

        df["humidity_change"] = (
            df["relative_humidity_2m"].diff()
        )

        df["wind_change"] = (
            df["wind_speed_10m"].diff()
        )

        # Rain

        if "rain" not in df.columns:

            df["rain"] = (
                df["precipitation"] > 0
            ).astype(int)

        df["rain_3h"] = (
            df["precipitation"]
            .rolling(
                3,
                min_periods=1
            )
            .sum()
        )

        df["rain_6h"] = (
            df["precipitation"]
            .rolling(
                6,
                min_periods=1
            )
            .sum()
        )

        # Wind gust

        df["wind_gust_3h_max"] = (
            df["wind_gusts_10m"]
            .rolling(
                3,
                min_periods=1
            )
            .max()
        )

        # Pressure change

        df["pressure_3h_change"] = (
            df["surface_pressure"]
            -
            df["surface_pressure"].shift(3)
        )

        # Missing values

        df = df.ffill()
        df = df.fillna(0)

        latest = df.iloc[-1]

        # Check model features

        missing_features = [

            feature

            for feature in features

            if feature not in df.columns

        ]

        if missing_features:

            return JSONResponse(
                status_code=500,
                content={

                    "error":
                        "Required model features "
                        "are missing",

                    "missing_features":
                        missing_features,

                    "available_columns":
                        list(df.columns)
                }
            )

        X = pd.DataFrame(

            [
                [
                    latest[feature]
                    for feature in features
                ]
            ],

            columns=features
        )

        # Prediction

        prediction = model.predict(X)[0]

        # Probability

        if hasattr(
            model,
            "predict_proba"
        ):

            probabilities = (
                model.predict_proba(X)[0]
            )

            if hasattr(
                model,
                "classes_"
            ):

                classes = list(
                    model.classes_
                )

                if 1 in classes:

                    risk_probability = (
                        probabilities[
                            classes.index(1)
                        ]
                        * 100
                    )

                else:

                    risk_probability = (
                        max(probabilities)
                        * 100
                    )

            else:

                risk_probability = (
                    max(probabilities)
                    * 100
                )

        else:

            risk_probability = (
                float(prediction)
                * 100
            )

        risk_probability = float(
            np.clip(
                risk_probability,
                0,
                100
            )
        )

        # Risk level

        if risk_probability >= 70:

            risk_level = "HIGH"

            warning = (
                "Severe-weather conditions "
                "detected. Early warning "
                "recommended."
            )

        elif risk_probability >= 40:

            risk_level = "MODERATE"

            warning = (
                "Moderate weather risk detected. "
                "Continue monitoring conditions."
            )

        else:

            risk_level = "LOW"

            warning = (
                "Weather conditions are "
                "currently within normal range."
            )

        return {

            "prediction":
                clean_value(prediction),

            "risk_probability":
                round(
                    risk_probability,
                    2
                ),

            "risk_level":
                risk_level,

            "warning":
                warning,

            "timestamp":
                str(
                    latest["timestamp"]
                )
        }

    except Exception as e:

        print(
            "Prediction error:",
            str(e)
        )

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )


# ============================================================
# 18. GRID API
# ============================================================

@app.get("/api/grid")
def get_grid():

    if grid_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Grid data not loaded"
            }
        )

    if len(grid_df) == 0:

        return {
            "points": []
        }

    points = []

    for _, row in grid_df.iterrows():

        point = {

            "latitude":
                float(row["latitude"]),

            "longitude":
                float(row["longitude"]),

            "risk_probability":
                float(
                    row["risk_probability"]
                ),

            "risk_level":
                str(
                    row["risk_level"]
                )
        }

        points.append(point)

    return {

        "location":
            "Hyderabad",

        "grid_points":
            points
    }


# ============================================================
# 19. RISK API
# ============================================================

@app.get("/api/risk")
def get_risk():

    if grid_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Grid data not loaded"
            }
        )

    if len(grid_df) == 0:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "No grid risk data available"
            }
        )

    max_risk = float(
        grid_df[
            "risk_probability"
        ].max()
    )

    if max_risk >= 70:

        risk_level = "HIGH"

    elif max_risk >= 40:

        risk_level = "MODERATE"

    else:

        risk_level = "LOW"

    if risk_level == "HIGH":

        warning = (
            "Severe-weather conditions "
            "detected. Early warning "
            "recommended."
        )

    elif risk_level == "MODERATE":

        warning = (
            "Moderate weather risk detected. "
            "Continue monitoring conditions."
        )

    else:

        warning = (
            "Weather conditions are "
            "currently within normal range."
        )

    return {

        "risk_probability":
            max_risk,

        "risk_level":
            risk_level,

        "warning":
            warning
    }


# ============================================================
# 20. SUMMARY API
# ============================================================

@app.get("/api/summary")
def get_summary():

    if weather_df is None:

        return JSONResponse(
            status_code=500,
            content={
                "error":
                    "Weather data unavailable"
            }
        )

    latest = weather_df.iloc[-1]

    if (
        grid_df is not None
        and len(grid_df) > 0
    ):

        max_risk = float(
            grid_df[
                "risk_probability"
            ].max()
        )

        high_points = int(
            (
                grid_df["risk_level"]
                == "HIGH"
            ).sum()
        )

        moderate_points = int(
            (
                grid_df["risk_level"]
                == "MODERATE"
            ).sum()
        )

        low_points = int(
            (
                grid_df["risk_level"]
                == "LOW"
            ).sum()
        )

    else:

        max_risk = 0.0

        high_points = 0
        moderate_points = 0
        low_points = 0

    if max_risk >= 70:

        risk_level = "HIGH"

    elif max_risk >= 40:

        risk_level = "MODERATE"

    else:

        risk_level = "LOW"

    return {

        "location":
            "Hyderabad",

        "observation_time":
            str(
                latest["timestamp"]
            ),

        "risk_probability":
            max_risk,

        "risk_level":
            risk_level,

        "grid_points":
            (
                len(grid_df)
                if grid_df is not None
                else 0
            ),

        "high_risk_points":
            high_points,

        "moderate_risk_points":
            moderate_points,

        "low_risk_points":
            low_points,

        "temperature":
            float(
                latest["temperature_2m"]
            ),

        "humidity":
            float(
                latest[
                    "relative_humidity_2m"
                ]
            ),

        "rainfall":
            float(
                latest["precipitation"]
            ),

        "wind_speed":
            float(
                latest["wind_speed_10m"]
            ),

        "wind_gust":
            float(
                latest["wind_gusts_10m"]
            ),

        "cloud_cover":
            float(
                latest["cloud_cover"]
            ),

        "pressure":
            float(
                latest["surface_pressure"]
            )
    }


# ============================================================
# 21. PROJECT INFORMATION
# ============================================================

@app.get("/api/info")
def get_info():

    return {

        "project":
            (
                "AI-Driven Hyper-Local "
                "Early Warning System "
                "for Severe Weather "
                "Nowcasting"
            ),

        "problem_statement":
            "SIH26077",

        "team":
            "InnovateX",

        "location":
            "Hyderabad",

        "latitude":
            17.385,

        "longitude":
            78.4867,

        "model":
            "Random Forest",

        "grid_points":
            (
                len(grid_df)
                if grid_df is not None
                else 0
            ),

        "live_locations":
            (
                len(live_weather_df)
                if live_weather_df is not None
                else 0
            ),

        "model_status":
            (
                "Loaded"
                if model is not None
                else "Not Loaded"
            ),

        "weather_status":
            (
                "Loaded"
                if weather_df is not None
                else "Not Loaded"
            ),

        "live_weather_status":
            (
                "Loaded"
                if live_weather_df is not None
                else "Not Loaded"
            ),

        "grid_status":
            (
                "Loaded"
                if grid_df is not None
                else "Not Loaded"
            )
    }


# ============================================================
# 22. STARTUP INFORMATION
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

print("=" * 60)