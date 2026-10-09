# ============================================================
# InnovateX - Live Weather Ingestion + Live Risk Engine
# Uses Open-Meteo live/current + hourly weather data.
# ============================================================

import json
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
TIMEZONE = "Asia/Kolkata"

# Cache prevents repeated API calls during rapid browser refreshes.
CACHE_SECONDS = 45
_CACHE = {}


HOURLY_VARIABLES = ",".join([
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "rain",
    "cloud_cover",
    "surface_pressure",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "vapour_pressure_deficit",
    "weather_code",
])


def _cache_key(points, include_history):
    coords = tuple(
        (round(float(p["latitude"]), 5),
         round(float(p["longitude"]), 5))
        for p in points
    )
    return (coords, bool(include_history))


def _fetch_open_meteo(points, include_history=False):
    """
    Fetch many coordinates in ONE Open-Meteo request.
    For risk prediction we request recent hourly history so
    change/rolling features can be calculated.
    """

    if not points:
        return []

    key = _cache_key(points, include_history)
    now = time.time()

    cached = _CACHE.get(key)

    if cached and (now - cached["time"]) < CACHE_SECONDS:
        return cached["data"]

    latitudes = ",".join(
        str(float(p["latitude"])) for p in points
    )

    longitudes = ",".join(
        str(float(p["longitude"])) for p in points
    )

    params = {
        "latitude": latitudes,
        "longitude": longitudes,
        "hourly": HOURLY_VARIABLES,
        "timezone": TIMEZONE,
        "past_hours": "6",
        "forecast_hours": "1",
        "temperature_unit": "celsius",
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }

    url = OPEN_METEO_URL + "?" + urllib.parse.urlencode(params)

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "InnovateX-SIH26077/1.0"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=20
    ) as response:

        payload = json.loads(
            response.read().decode("utf-8")
        )

    # Multiple coordinates return a list.
    # A single coordinate can return one dictionary.
    if isinstance(payload, dict):
        results = [payload]
    else:
        results = payload

    if len(results) != len(points):
        raise RuntimeError(
            "Open-Meteo returned "
            f"{len(results)} locations for "
            f"{len(points)} requested locations."
        )

    _CACHE[key] = {
        "time": now,
        "data": results
    }

    return results


def _hourly_dataframe(api_result):
    hourly = api_result.get("hourly", {})

    if not hourly or "time" not in hourly:
        raise RuntimeError(
            "No hourly weather data returned by Open-Meteo."
        )

    df = pd.DataFrame(hourly)

    df["timestamp"] = pd.to_datetime(
        df["time"]
    )

    df = df.drop(
        columns=["time"],
        errors="ignore"
    )

    # Make sure expected numeric weather columns exist.
    numeric_columns = [
        "temperature_2m",
        "relative_humidity_2m",
        "precipitation",
        "rain",
        "cloud_cover",
        "surface_pressure",
        "wind_speed_10m",
        "wind_direction_10m",
        "wind_gusts_10m",
        "vapour_pressure_deficit",
        "weather_code",
    ]

    for column in numeric_columns:
        if column not in df.columns:
            df[column] = 0.0

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    return df


def _add_model_features(df):
    """
    Same feature-engineering logic used by the existing
    /api/predict route, applied to the live hourly data.
    """

    df = df.copy()

    df["hour"] = df["timestamp"].dt.hour
    df["day"] = df["timestamp"].dt.day
    df["month"] = df["timestamp"].dt.month
    df["day_of_week"] = df["timestamp"].dt.dayofweek

    df["hour_sin"] = np.sin(
        2 * np.pi * df["hour"] / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * df["hour"] / 24
    )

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

    if "rain" not in df.columns:
        df["rain"] = (
            df["precipitation"] > 0
        ).astype(int)

    df["rain_3h"] = (
        df["precipitation"]
        .rolling(3, min_periods=1)
        .sum()
    )

    df["rain_6h"] = (
        df["precipitation"]
        .rolling(6, min_periods=1)
        .sum()
    )

    df["wind_gust_3h_max"] = (
        df["wind_gusts_10m"]
        .rolling(3, min_periods=1)
        .max()
    )

    df["pressure_3h_change"] = (
        df["surface_pressure"]
        - df["surface_pressure"].shift(3)
    )

    df = df.ffill().fillna(0)

    return df


def _predict_live_risk(api_result, model, features):
    if model is None:
        return None

    df = _hourly_dataframe(api_result)
    df = _add_model_features(df)

    latest = df.iloc[-1]

    # Build exactly the columns expected by the trained model.
    values = {}

    for feature in features:
        if feature in df.columns:
            values[feature] = latest[feature]
        else:
            # Keep the live pipeline robust if the saved model contains
            # an older feature that the live API does not provide.
            values[feature] = 0.0

    X = pd.DataFrame(
        [[values[f] for f in features]],
        columns=features
    )

    prediction = model.predict(X)[0]

    probability = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)[0]
        classes = list(
            getattr(model, "classes_", [])
        )

        if 1 in classes:
            probability = (
                probabilities[classes.index(1)]
                * 100
            )
        elif len(probabilities):
            probability = max(probabilities) * 100

    if probability is None:
        probability = float(prediction) * 100

    probability = float(
        np.clip(
            probability,
            0,
            100
        )
    )

    if probability >= 70:
        level = "HIGH"
    elif probability >= 40:
        level = "MODERATE"
    else:
        level = "LOW"

    return {
        "prediction": int(prediction)
        if isinstance(prediction, (np.integer, int))
        else float(prediction),

        "risk_probability": round(
            probability,
            2
        ),

        "risk_level": level
    }


def get_live_points(
    points,
    model=None,
    features=None,
    include_risk=False
):
    """
    points:
        [
            {
                "name": "...",
                "latitude": 17.38,
                "longitude": 78.48
            }
        ]

    Returns normalized live weather records.
    """

    if not points:
        return []

    api_results = _fetch_open_meteo(
        points,
        include_history=include_risk
    )

    output = []

    for point, api_result in zip(
        points,
        api_results
    ):

        current = api_result.get(
            "current"
        )

        # Current conditions are not requested separately because
        # hourly data gives us the current/last available hour.
        hourly_df = _hourly_dataframe(
            api_result
        )

        latest = hourly_df.iloc[-1]

        record = {
            "name": point.get(
                "name",
                point.get("local_area", "")
            ),

            "location": point.get(
                "location",
                point.get("main_location", "")
            ),

            "main_location": point.get(
                "main_location",
                point.get("location", "")
            ),

            "local_area": point.get(
                "local_area",
                point.get("name", "")
            ),

            "latitude": float(
                point["latitude"]
            ),

            "longitude": float(
                point["longitude"]
            ),

            "timestamp": str(
                latest["timestamp"]
            ),

            "temperature_2m": float(
                latest["temperature_2m"]
            ),

            "temperature": float(
                latest["temperature_2m"]
            ),

            "relative_humidity_2m": float(
                latest["relative_humidity_2m"]
            ),

            "humidity": float(
                latest["relative_humidity_2m"]
            ),

            "surface_pressure": float(
                latest["surface_pressure"]
            ),

            "pressure": float(
                latest["surface_pressure"]
            ),

            "precipitation": float(
                latest["precipitation"]
            ),

            "rain": float(
                latest["rain"]
            ),

            "cloud_cover": float(
                latest["cloud_cover"]
            ),

            "wind_speed_10m": float(
                latest["wind_speed_10m"]
            ),

            "wind_speed": float(
                latest["wind_speed_10m"]
            ),

            "wind_direction_10m": float(
                latest["wind_direction_10m"]
            ),

            "wind_gusts_10m": float(
                latest["wind_gusts_10m"]
            ),

            "wind_gust": float(
                latest["wind_gusts_10m"]
            ),

            "vapour_pressure_deficit": float(
                latest["vapour_pressure_deficit"]
            ),

            "weather_code": int(
                latest["weather_code"]
            )
        }

        if include_risk and model is not None:
            risk = _predict_live_risk(
                api_result,
                model,
                features or []
            )

            if risk:
                record.update(risk)

        output.append(record)

    return output
