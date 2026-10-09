// ============================================================
// INNOVATEX SIH26077 DASHBOARD
// DYNAMIC HYPER-LOCAL WEATHER + AI RISK
// ============================================================


// ============================================================
// GLOBAL VARIABLES
// ============================================================

let localWeatherData = [];

let riskMapInstance = null;
let riskMapMarkersLayer = null;

let dashboardRefreshing = false;

const MAIN_LOCATIONS = [
    "Hyderabad",
    "Secunderabad",
    "Warangal",
    "Vijayawada",
    "Visakhapatnam",
    "Nizamabad",
    "Karimnagar",
    "Khammam"
];


// ============================================================
// GET CURRENT SELECTED LOCATION
// ============================================================

function getSelectedLocation() {

    const selector =
        document.getElementById("mainLocationSelector");

    if (!selector || !selector.value) {
        return "Hyderabad";
    }

    return selector.value;
}


// ============================================================
// LOAD CURRENT WEATHER + AI PREDICTION
// ============================================================

async function loadWeather() {

    const mainLocation =
        getSelectedLocation();

    console.log(
        "Loading current weather for:",
        mainLocation
    );

    try {

        // ----------------------------------------------------
        // CURRENT WEATHER
        // ----------------------------------------------------

        const weatherResponse =
            await fetch(
                `/api/weather?main_location=${encodeURIComponent(mainLocation)}&t=${Date.now()}`
            );

        if (!weatherResponse.ok) {

            throw new Error(
                "Weather API failed: " +
                weatherResponse.status
            );
        }

        const weatherData =
            await weatherResponse.json();

        const weather =
            weatherData.weather || weatherData;

        if (!weather) {

            throw new Error(
                "Weather data is missing"
            );
        }

        console.log(
            "Current weather:",
            weather
        );


        // ----------------------------------------------------
        // UPDATE TOP LOCATION NAME
        // ----------------------------------------------------

       // ----------------------------------------------------
// UPDATE TOP LOCATION
// ----------------------------------------------------
const mainLocationName =
    document.getElementById("mainLocationName");

if (mainLocationName) {
    mainLocationName.textContent =
        `📍 ${mainLocation}`;

    console.log(
        "TOP LOCATION UPDATED TO:",
        mainLocation
    );
} else {
    console.warn(
        "mainLocationName element not found"
    );
}

        // ----------------------------------------------------
        // UPDATE TOP LOCATION CARD
        // ----------------------------------------------------

        // ----------------------------------------------------
// UPDATE TOP LOCATION CARD
// ----------------------------------------------------
const locationHeading =
    document.querySelector(".location-card h2");

if (locationHeading) {
    locationHeading.textContent = `📍 ${mainLocation}`;
    console.log("TOP LOCATION UPDATED TO:", mainLocation);
} else {
    console.warn(
        "Top location heading (.location-card h2) was not found."
    );
}


        // ----------------------------------------------------
        // TIMESTAMP
        // ----------------------------------------------------

        const timestampElement =
            document.getElementById(
                "timestamp"
            );

        if (timestampElement) {

            timestampElement.textContent =
                `Latest observation: ${
                    weather.timestamp || "Unavailable"
                }`;
        }


        // ----------------------------------------------------
        // TEMPERATURE
        // ----------------------------------------------------

        const temperatureElement =
            document.getElementById(
                "temperature"
            );

        if (temperatureElement) {

            temperatureElement.textContent =
                Number(
                    weather.temperature ?? 0
                ).toFixed(1);
        }


        // ----------------------------------------------------
        // HUMIDITY
        // ----------------------------------------------------

        const humidityElement =
            document.getElementById(
                "humidity"
            );

        if (humidityElement) {

            humidityElement.textContent =
                Number(
                    weather.humidity ?? 0
                ).toFixed(0);
        }


        // ----------------------------------------------------
        // RAINFALL
        // ----------------------------------------------------

        const rainfallElement =
            document.getElementById(
                "rainfall"
            );

        if (rainfallElement) {

            rainfallElement.textContent =
                Number(
                    weather.rainfall ??
                    weather.rain ??
                    weather.precipitation ??
                    0
                ).toFixed(1);
        }


        // ----------------------------------------------------
        // WIND SPEED
        // ----------------------------------------------------

        const windSpeedElement =
            document.getElementById(
                "windSpeed"
            );

        if (windSpeedElement) {

            windSpeedElement.textContent =
                Number(
                    weather.wind_speed ??
                    weather.wind_speed_10m ??
                    0
                ).toFixed(1);
        }


        // ----------------------------------------------------
        // WIND GUST
        // ----------------------------------------------------

        const windGustElement =
            document.getElementById(
                "windGust"
            );

        if (windGustElement) {

            windGustElement.textContent =
                Number(
                    weather.wind_gust ??
                    weather.wind_gusts_10m ??
                    0
                ).toFixed(1);
        }


        // ----------------------------------------------------
        // CLOUD COVER
        // ----------------------------------------------------

        const cloudCoverElement =
            document.getElementById(
                "cloudCover"
            );

        if (cloudCoverElement) {

            cloudCoverElement.textContent =
                Number(
                    weather.cloud_cover ?? 0
                ).toFixed(0);
        }


        // ----------------------------------------------------
        // PRESSURE
        // ----------------------------------------------------

        const pressureElement =
            document.getElementById(
                "pressure"
            );

        if (pressureElement) {

            pressureElement.textContent =
                Number(
                    weather.pressure ??
                    weather.surface_pressure ??
                    0
                ).toFixed(1);
        }


        // ====================================================
        // AI PREDICTION
        // ====================================================

        const predictionResponse =
            await fetch(
                `/api/predict?main_location=${encodeURIComponent(mainLocation)}&t=${Date.now()}`
            );

        if (!predictionResponse.ok) {

            throw new Error(
                "Prediction API failed: " +
                predictionResponse.status
            );
        }

        const prediction =
            await predictionResponse.json();

        console.log(
            "AI prediction:",
            prediction
        );


        // ----------------------------------------------------
        // RISK PROBABILITY
        // ----------------------------------------------------

        const riskProbabilityElement =
            document.getElementById(
                "riskProbability"
            );

        if (riskProbabilityElement) {

            const probability =
                Number(
                    prediction.risk_probability ??
                    prediction.probability ??
                    0
                );

            riskProbabilityElement.textContent =
                `${probability.toFixed(2)}%`;
        }


        // ----------------------------------------------------
        // RISK LEVEL
        // ----------------------------------------------------

        const riskElement =
            document.getElementById(
                "riskLevel"
            );

        if (riskElement) {

            const riskLevel =
                String(
                    prediction.risk_level ||
                    prediction.risk ||
                    "UNKNOWN"
                ).toUpperCase();

            riskElement.textContent =
                riskLevel;

            riskElement.className =
                "risk-level " +
                riskLevel.toLowerCase();
        }


        // ----------------------------------------------------
        // WARNING
        // ----------------------------------------------------

        const warningElement =
            document.getElementById(
                "warning"
            );

        if (warningElement) {

            warningElement.textContent =
                prediction.warning ||
                "Weather conditions are currently within normal range.";
        }

    }
    catch (error) {

        console.error(
            "Dashboard weather loading error:",
            error
        );

        const warningElement =
            document.getElementById(
                "warning"
            );

        if (warningElement) {

            warningElement.textContent =
                "Unable to load AI weather prediction.";
        }
    }
}


// ============================================================
// LOAD 25-POINT HYPER-LOCAL RISK GRID
// ============================================================

async function loadGrid() {

    const container =
        document.getElementById(
            "gridContainer"
        );

    if (!container) {

        console.error(
            "gridContainer not found"
        );

        return;
    }

    const mainLocation =
        getSelectedLocation();

    console.log(
        "Loading risk grid for:",
        mainLocation
    );

    try {

        const response =
            await fetch(
                `/api/grid?main_location=${encodeURIComponent(mainLocation)}&t=${Date.now()}`
            );

        if (!response.ok) {

            throw new Error(
                "Grid API failed: " +
                response.status
            );
        }

        const data =
            await response.json();

        console.log(
            "Selected location grid:",
            data
        );

        const points =
            Array.isArray(data)
                ? data
                : (
                    data.grid_points ||
                    data.points ||
                    []
                );

        container.innerHTML = "";

        if (
            !Array.isArray(points) ||
            points.length === 0
        ) {

            container.innerHTML = `
                <p>
                    No grid points available for
                    ${mainLocation}.
                </p>
            `;

            return;
        }


        // ----------------------------------------------------
        // CREATE GRID CARDS
        // ----------------------------------------------------

        points.forEach(
            (point, index) => {

                const risk =
                    String(
                        point.risk_level ||
                        point.risk ||
                        "UNKNOWN"
                    ).toUpperCase();

                const probability =
                    Number(
                        point.risk_probability ??
                        point.probability ??
                        0
                    );

                const latitude =
                    Number(
                        point.latitude ??
                        point.lat ??
                        0
                    );

                const longitude =
                    Number(
                        point.longitude ??
                        point.lon ??
                        point.lng ??
                        0
                    );

                const areaName =
                    point.local_area ||
                    point.name ||
                    `Point ${index + 1}`;


                const card =
                    document.createElement(
                        "div"
                    );

                card.className =
                    "grid-point " +
                    risk.toLowerCase();


                card.innerHTML = `
                    <div class="grid-number">
                        📍 ${areaName}
                    </div>

                    <div class="grid-risk">
                        ${risk}
                    </div>

                    <div class="grid-probability">
                        ${probability.toFixed(2)}%
                    </div>

                    <div class="grid-location">
                        ${latitude.toFixed(4)},
                        ${longitude.toFixed(4)}
                    </div>
                `;

                container.appendChild(card);
            }
        );


        console.log(
            `Grid loaded for ${mainLocation}:`,
            points.length,
            "points"
        );

    }
    catch (error) {

        console.error(
            "GRID ERROR:",
            error
        );

        container.innerHTML = `
            <p style="
                color:red;
                font-weight:bold;
            ">
                Grid loading error:
                ${error.message}
            </p>
        `;
    }
}


// ============================================================
// INITIALIZE AI RISK MAP
// ============================================================

async function loadRiskMap() {

    const mapElement =
        document.getElementById(
            "riskMap"
        );

    if (!mapElement) {

        console.warn(
            "riskMap element not found"
        );

        return;
    }


    const mainLocation =
        getSelectedLocation();

    console.log(
        "Loading risk map for:",
        mainLocation
    );


    try {

        const response =
            await fetch(
                `/api/grid?main_location=${encodeURIComponent(mainLocation)}&t=${Date.now()}`
            );

        if (!response.ok) {

            throw new Error(
                "Risk map API failed: " +
                response.status
            );
        }


        const data =
            await response.json();


        const points =
            Array.isArray(data)
                ? data
                : (
                    data.grid_points ||
                    data.points ||
                    []
                );


        if (
            !Array.isArray(points) ||
            points.length === 0
        ) {

            mapElement.innerHTML =
                "<p>No risk data available.</p>";

            return;
        }


        // ----------------------------------------------------
        // CREATE MAP ONLY ONCE
        // ----------------------------------------------------

        if (!riskMapInstance) {

            riskMapInstance =
                L.map(
                    "riskMap"
                );


            L.tileLayer(
                "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
                {
                    maxZoom: 19,
                    attribution:
                        "&copy; OpenStreetMap contributors"
                }
            ).addTo(
                riskMapInstance
            );


            riskMapMarkersLayer =
                L.layerGroup()
                    .addTo(
                        riskMapInstance
                    );
        }


        // ----------------------------------------------------
        // REMOVE OLD MARKERS
        // ----------------------------------------------------

        riskMapMarkersLayer.clearLayers();


        const bounds = [];


        // ----------------------------------------------------
        // ADD NEW RISK POINTS
        // ----------------------------------------------------

        points.forEach(
            (point, index) => {

                const latitude =
                    Number(
                        point.latitude ??
                        point.lat ??
                        0
                    );

                const longitude =
                    Number(
                        point.longitude ??
                        point.lon ??
                        point.lng ??
                        0
                    );


                if (
                    !Number.isFinite(latitude) ||
                    !Number.isFinite(longitude)
                ) {

                    return;
                }


                bounds.push(
                    [
                        latitude,
                        longitude
                    ]
                );


                const risk =
                    String(
                        point.risk_level ||
                        point.risk ||
                        "UNKNOWN"
                    ).toUpperCase();


                const probability =
                    Number(
                        point.risk_probability ??
                        point.probability ??
                        0
                    );


                let color =
                    "#777777";


                if (
                    risk === "LOW"
                ) {

                    color =
                        "#28a745";
                }
                else if (
                    risk === "MODERATE" ||
                    risk === "MEDIUM"
                ) {

                    color =
                        "#f0ad4e";
                }
                else if (
                    risk === "HIGH"
                ) {

                    color =
                        "#dc3545";
                }


                const marker =
                    L.circleMarker(
                        [
                            latitude,
                            longitude
                        ],
                        {
                            radius: 9,
                            color: "#ffffff",
                            weight: 2,
                            fillColor: color,
                            fillOpacity: 0.85
                        }
                    );


                marker.bindPopup(`
                    <div>
                        <h3>
                            📍 Risk Point ${index + 1}
                        </h3>

                        <p>
                            <strong>Location:</strong>
                            ${mainLocation}
                        </p>

                        <p>
                            <strong>Risk:</strong>
                            ${risk}
                        </p>

                        <p>
                            <strong>Probability:</strong>
                            ${probability.toFixed(2)}%
                        </p>

                        <p>
                            <strong>Latitude:</strong>
                            ${latitude.toFixed(4)}
                        </p>

                        <p>
                            <strong>Longitude:</strong>
                            ${longitude.toFixed(4)}
                        </p>
                    </div>
                `);


                marker.addTo(
                    riskMapMarkersLayer
                );
            }
        );


        // ----------------------------------------------------
        // FIT MAP TO CURRENT LOCATION
        // ----------------------------------------------------

        if (
            bounds.length === 1
        ) {

            riskMapInstance.setView(
                bounds[0],
                12
            );

        }
        else if (
            bounds.length > 1
        ) {

            riskMapInstance.fitBounds(
                bounds,
                {
                    padding: [
                        30,
                        30
                    ],
                    maxZoom: 13
                }
            );
        }


        setTimeout(
            () => {

                if (riskMapInstance) {

                    riskMapInstance.invalidateSize();
                }

            },
            300
        );


        console.log(
            "Risk map loaded for:",
            mainLocation,
            "Points:",
            points.length
        );

    }
    catch (error) {

        console.error(
            "Risk map loading error:",
            error
        );
    }
}


// ============================================================
// LOAD HYPER-LOCAL WEATHER FOR SELECTED LOCATION
// ============================================================

async function updateLocalWeatherLocation() {

    const selector =
        document.getElementById(
            "mainLocationSelector"
        );

    if (!selector) {

        console.error(
            "mainLocationSelector not found"
        );

        return;
    }


    const mainLocation =
        selector.value ||
        "Hyderabad";


    console.log(
        "Loading local weather for:",
        mainLocation
    );


    // --------------------------------------------------------
    // UPDATE LOCATION NAME
    // --------------------------------------------------------

    const mainLocationName =
        document.getElementById(
            "mainLocationName"
        );

    if (mainLocationName) {

        mainLocationName.textContent =
            mainLocation;
    }


    try {

        const response =
            await fetch(
                `/api/local-weather/${encodeURIComponent(mainLocation)}?t=${Date.now()}`
            );


        if (!response.ok) {

            throw new Error(
                `Local weather API failed: ${response.status}`
            );
        }


        const data =
            await response.json();


        console.log(
            "Local weather API response:",
            data
        );


        // ----------------------------------------------------
        // GET AREAS
        // ----------------------------------------------------

        if (
            Array.isArray(data.areas)
        ) {

            localWeatherData =
                data.areas;

        }
        else if (
            Array.isArray(data.live_weather)
        ) {

            localWeatherData =
                data.live_weather;

        }
        else if (
            Array.isArray(data)
        ) {

            localWeatherData =
                data;

        }
        else {

            localWeatherData =
                [];
        }


        console.log(
            "Local weather areas loaded:",
            localWeatherData.length
        );


        if (
            localWeatherData.length === 0
        ) {

            throw new Error(
                "No local weather areas returned"
            );
        }


        // ----------------------------------------------------
        // NORMALIZE FIELD NAMES
        // ----------------------------------------------------

        localWeatherData =
            localWeatherData.map(
                weather => ({

                    ...weather,

                    main_location:
                        weather.main_location ||
                        mainLocation,

                    local_area:
                        weather.local_area ||
                        weather.name ||
                        "Local Area",

                    latitude:
                        Number(
                            weather.latitude ??
                            0
                        ),

                    longitude:
                        Number(
                            weather.longitude ??
                            0
                        ),

                    temperature_2m:
                        weather.temperature_2m ??
                        weather.temperature ??
                        0,

                    relative_humidity_2m:
                        weather.relative_humidity_2m ??
                        weather.humidity ??
                        0,

                    surface_pressure:
                        weather.surface_pressure ??
                        weather.pressure ??
                        0,

                    precipitation:
                        weather.precipitation ??
                        0,

                    rain:
                        weather.rain ??
                        weather.precipitation ??
                        0,

                    wind_speed_10m:
                        weather.wind_speed_10m ??
                        weather.wind_speed ??
                        0,

                    wind_gusts_10m:
                        weather.wind_gusts_10m ??
                        weather.wind_gust ??
                        0,

                    cloud_cover:
                        weather.cloud_cover ??
                        0
                })
            );


        // ----------------------------------------------------
        // DISPLAY LOCAL WEATHER CARDS
        // ----------------------------------------------------

        renderLocalWeatherCards(
            mainLocation
        );


        // ----------------------------------------------------
        // REFRESH RISK GRID
        // ----------------------------------------------------

        await loadGrid();


        // ----------------------------------------------------
        // REFRESH RISK MAP
        // ----------------------------------------------------

        await loadRiskMap();


        // ----------------------------------------------------
        // SHOW FIRST LOCAL AREA
        // ----------------------------------------------------

        const firstArea =
            localWeatherData.find(
                item =>
                    String(
                        item.main_location
                    ).toLowerCase() ===
                    String(
                        mainLocation
                    ).toLowerCase()
            );


        if (firstArea) {

            showLocalAreaDetails(
                firstArea
            );
        }


        console.log(
            "Selected location fully loaded:",
            mainLocation
        );

    }
    catch (error) {

        console.error(
            "Local weather loading error:",
            error
        );


        const container =
            document.getElementById(
                "localAreasContainer"
            );


        if (container) {

            container.innerHTML = `
                <div style="
                    padding:20px;
                    color:#dc2626;
                    font-weight:bold;
                    background:#fee2e2;
                    border-radius:10px;
                ">

                    ❌ Unable to load local weather.

                    <br>

                    <small>
                        ${error.message}
                    </small>

                </div>
            `;
        }
    }
}


// ============================================================
// RENDER LOCAL WEATHER CARDS
// ============================================================

function renderLocalWeatherCards(
    mainLocation
) {

    const container =
        document.getElementById(
            "localAreasContainer"
        );


    if (!container) {

        return;
    }


    const areas =
        localWeatherData.filter(
            item =>
                String(
                    item.main_location
                ).toLowerCase() ===
                String(
                    mainLocation
                ).toLowerCase()
        );


    console.log(
        "Rendering local cards:",
        mainLocation,
        areas.length
    );


    if (
        areas.length === 0
    ) {

        container.innerHTML = `
            <p>
                No local weather data available
                for ${mainLocation}.
            </p>
        `;

        return;
    }


    // --------------------------------------------------------
    // CREATE CARDS
    // --------------------------------------------------------

    container.innerHTML =
        areas.map(
            weather => {

                const temperature =
                    Number(
                        weather.temperature_2m ??
                        0
                    ).toFixed(1);


                const humidity =
                    Number(
                        weather.relative_humidity_2m ??
                        0
                    ).toFixed(0);


                const rain =
                    Number(
                        weather.rain ??
                        weather.precipitation ??
                        0
                    ).toFixed(1);


                const wind =
                    Number(
                        weather.wind_speed_10m ??
                        0
                    ).toFixed(1);


                return `

                    <div
                        class="local-weather-card"
                        data-area="${weather.local_area}"
                    >

                        <div class="local-area-name">

                            📍
                            ${weather.local_area}

                        </div>


                        <div class="local-weather-value">

                            🌡️
                            ${temperature} °C

                        </div>


                        <div>

                            💧
                            Humidity:
                            ${humidity}%

                        </div>


                        <div>

                            🌧️
                            Rain:
                            ${rain} mm

                        </div>


                        <div>

                            💨
                            Wind:
                            ${wind} km/h

                        </div>

                    </div>

                `;
            }
        ).join("");


    // --------------------------------------------------------
    // CARD CLICK EVENTS
    // --------------------------------------------------------

    const cards =
        container.querySelectorAll(
            ".local-weather-card"
        );


    cards.forEach(
        card => {

            card.addEventListener(
                "click",
                function () {

                    const areaName =
                        this.dataset.area;


                    const weather =
                        localWeatherData.find(
                            item =>
                                String(
                                    item.main_location
                                ).toLowerCase() ===
                                String(
                                    mainLocation
                                ).toLowerCase() &&

                                String(
                                    item.local_area
                                ) ===
                                String(
                                    areaName
                                )
                        );


                    if (weather) {

                        showLocalAreaDetails(
                            weather
                        );
                    }
                }
            );
        }
    );
}


// ============================================================
// SHOW LOCAL AREA DETAILS
// ============================================================

function showLocalAreaDetails(
    weather
) {

    const details =
        document.getElementById(
            "localAreaDetails"
        );


    if (!details) {

        return;
    }


    const temperature =
        Number(
            weather.temperature_2m ??
            0
        ).toFixed(1);


    const humidity =
        Number(
            weather.relative_humidity_2m ??
            0
        ).toFixed(0);


    const rain =
        Number(
            weather.rain ??
            weather.precipitation ??
            0
        ).toFixed(1);


    const wind =
        Number(
            weather.wind_speed_10m ??
            0
        ).toFixed(1);


    const gust =
        Number(
            weather.wind_gusts_10m ??
            0
        ).toFixed(1);


    const cloud =
        Number(
            weather.cloud_cover ??
            0
        ).toFixed(0);


    const pressure =
        Number(
            weather.surface_pressure ??
            0
        ).toFixed(1);


    details.innerHTML = `

        <div class="local-area-detail-card">

            <h3>
                📍
                ${weather.local_area}
            </h3>


            <p>
                <strong>
                    ${weather.main_location}
                </strong>
            </p>


            <div class="detail-grid">


                <div>

                    🌡️

                    <strong>
                        ${temperature} °C
                    </strong>

                    <small>
                        Temperature
                    </small>

                </div>


                <div>

                    💧

                    <strong>
                        ${humidity}%
                    </strong>

                    <small>
                        Humidity
                    </small>

                </div>


                <div>

                    🌧️

                    <strong>
                        ${rain} mm
                    </strong>

                    <small>
                        Rain
                    </small>

                </div>


                <div>

                    💨

                    <strong>
                        ${wind} km/h
                    </strong>

                    <small>
                        Wind
                    </small>

                </div>


                <div>

                    🌪️

                    <strong>
                        ${gust} km/h
                    </strong>

                    <small>
                        Wind Gust
                    </small>

                </div>


                <div>

                    ☁️

                    <strong>
                        ${cloud}%
                    </strong>

                    <small>
                        Cloud Cover
                    </small>

                </div>


                <div>

                    📉

                    <strong>
                        ${pressure} hPa
                    </strong>

                    <small>
                        Pressure
                    </small>

                </div>


            </div>


            <p class="coordinates">

                📍 Coordinates:

                ${Number(
                    weather.latitude
                ).toFixed(4)},

                ${Number(
                    weather.longitude
                ).toFixed(4)}

            </p>

        </div>

    `;
}


// ============================================================
// CREATE LOCATION DROPDOWN
// ============================================================

function setupLocationSelector() {

    const selector =
        document.getElementById(
            "mainLocationSelector"
        );


    if (!selector) {

        console.error(
            "mainLocationSelector not found"
        );

        return null;
    }


    // --------------------------------------------------------
    // REMEMBER EXISTING SELECTION
    // --------------------------------------------------------

    const previousValue =
        selector.value ||
        "Hyderabad";


    // --------------------------------------------------------
    // CREATE OPTIONS ONLY IF NECESSARY
    // --------------------------------------------------------

    if (
        selector.options.length === 0
    ) {

        MAIN_LOCATIONS.forEach(
            location => {

                const option =
                    document.createElement(
                        "option"
                    );

                option.value =
                    location;

                option.textContent =
                    location;

                selector.appendChild(
                    option
                );
            }
        );
    }


    // --------------------------------------------------------
    // KEEP CURRENT LOCATION
    // --------------------------------------------------------

    if (
        MAIN_LOCATIONS.includes(
            previousValue
        )
    ) {

        selector.value =
            previousValue;

    }
    else {

        selector.value =
            "Hyderabad";
    }


    // --------------------------------------------------------
    // ADD CHANGE EVENT ONLY ONCE
    // --------------------------------------------------------

    if (
        selector.dataset.listenerAttached !==
        "true"
    ) {

        selector.addEventListener(
    "change",
    async function () {

        if (dashboardRefreshing) {
            return;
        }

        console.log(
            "Main location changed to:",
            selector.value
        );

        await loadWeather();

        await updateLocalWeatherLocation();

        await loadAIExplanation();

        await loadEarlyWarning();
        await loadWeatherAnalytics();

        await loadHyperlocalIntelligence();
        await loadDashboardSummary();
        await loadAIModelIntelligence();
        await loadAlertHistory();
        await loadRealtimeAlert();
    }
);

        selector.dataset.listenerAttached =
            "true";
    }


    return selector;
}


// ============================================================
// INITIALIZE COMPLETE DASHBOARD
// ============================================================

async function initializeDashboard() {

    if (dashboardRefreshing) {

        console.log(
            "Dashboard refresh already running."
        );

        return;
    }


    dashboardRefreshing =
        true;


    console.log(
        "Initializing InnovateX dashboard..."
    );


    try {

        // ----------------------------------------------------
        // SETUP LOCATION SELECTOR
        // ----------------------------------------------------

        setupLocationSelector();
        setupRealtimeAlertClose();


        // ----------------------------------------------------
        // LOAD CURRENT WEATHER + AI RISK
        // ----------------------------------------------------

        await loadWeather();


        // ----------------------------------------------------
        // LOAD SELECTED LOCATION LOCAL WEATHER
        // ----------------------------------------------------

        await updateLocalWeatherLocation();
        await loadAIExplanation();
        await loadEarlyWarning();
        await loadWeatherAnalytics();
        await loadHyperlocalIntelligence();
        await loadDashboardSummary();
        await loadAIModelIntelligence();
        await loadAlertHistory();
        await loadRealtimeAlert();

        console.log(
            "InnovateX dashboard loaded successfully."
        );

    }
    catch (error) {

        console.error(
            "Dashboard initialization error:",
            error
        );

    }
    finally {

        dashboardRefreshing =
            false;
    }
}


// ============================================================
// START DASHBOARD
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    function () {

        initializeDashboard();

    }
);


// ============================================================
// AUTO REFRESH EVERY 60 SECONDS
// ============================================================

setInterval(
    async function () {

        console.log(
            "Refreshing InnovateX dashboard..."
        );


        // IMPORTANT:
        // Do NOT recreate the dropdown.
        // Keep whatever location the user selected.

        if (!dashboardRefreshing) {

            await initializeDashboard();
    

        }

    },
    60000
);
// ============================================================
// AI RISK EXPLANATION
// ============================================================

async function loadAIExplanation() {

    const mainLocation = getSelectedLocation();

    try {

        console.log(
            "Loading AI explanation for:",
            mainLocation
        );

        const response = await fetch(
            `/api/predict?location=${encodeURIComponent(mainLocation)}`
        );

        if (!response.ok) {
            throw new Error(
                `AI prediction request failed: ${response.status}`
            );
        }

        const data = await response.json();

        // ----------------------------------------------------
        // Location
        // ----------------------------------------------------

        const locationElement =
            document.getElementById(
                "aiExplanationLocation"
            );

        if (locationElement) {
            locationElement.textContent =
                data.location || mainLocation;
        }


        // ----------------------------------------------------
        // Risk level
        // ----------------------------------------------------

        const riskLevel =
            String(
                data.risk_level ||
                data.riskLevel ||
                "LOW"
            ).toUpperCase();

        const riskLevelElement =
            document.getElementById(
                "aiRiskLevel"
            );

        if (riskLevelElement) {
            riskLevelElement.textContent =
                riskLevel + " RISK";
        }


        // ----------------------------------------------------
        // Risk icon
        // ----------------------------------------------------

        const riskIcon =
            document.getElementById(
                "aiRiskIcon"
            );

        if (riskIcon) {

            if (riskLevel === "HIGH") {
                riskIcon.textContent = "🔴";
            }

            else if (riskLevel === "MODERATE") {
                riskIcon.textContent = "🟠";
            }

            else {
                riskIcon.textContent = "🟢";
            }
        }


        // ----------------------------------------------------
        // Risk probability
        // ----------------------------------------------------

        const probabilityElement =
            document.getElementById(
                "aiRiskProbability"
            );

        if (probabilityElement) {

            let probability = Number(
                data.risk_probability ??
                data.probability ??
                0
            );

            /*
             * If backend ever returns probability
             * between 0 and 1, convert it to percentage.
             */
            if (
                probability >= 0 &&
                probability <= 1
            ) {
                probability *= 100;
            }

            probabilityElement.textContent =
                `${probability.toFixed(2)}%`;
        }


        // ----------------------------------------------------
        // Explanation summary
        // ----------------------------------------------------

        const summaryElement =
            document.getElementById(
                "aiExplanationSummary"
            );

        if (summaryElement) {

            summaryElement.textContent =
                data.explanation_summary ||
                data.explanation?.summary ||
                data.warning ||
                "AI assessment available.";
        }


        // ----------------------------------------------------
        // Risk factors
        // ----------------------------------------------------

        const factorsContainer =
            document.getElementById(
                "aiRiskFactors"
            );

        if (!factorsContainer) {
            return;
        }

        const factors =
            data.risk_factors ||
            data.explanation?.factors ||
            [];

        factorsContainer.innerHTML = "";


        if (!factors.length) {

            factorsContainer.innerHTML = `
                <div class="ai-factor-loading">
                    No significant contributing factors detected.
                </div>
            `;

            return;
        }


        // ----------------------------------------------------
        // Render factors
        // ----------------------------------------------------

        factors.forEach(function (factor) {

            const impact =
                String(
                    factor.impact || "Low"
                );

            const card =
                document.createElement("div");

            card.className =
                "ai-factor";

            card.innerHTML = `

                <div class="ai-factor-title">

                    <span>
                        ${factor.factor || "Weather Factor"}
                    </span>

                    <span class="ai-factor-impact">
                        ${impact}
                    </span>

                </div>

                <div class="ai-factor-value">
                    ${factor.value || "--"}
                </div>

                <div class="ai-factor-reason">
                    ${factor.reason || ""}
                </div>

            `;

            factorsContainer.appendChild(card);

        });


        console.log(
            "AI explanation loaded successfully:",
            data
        );

    }

    catch (error) {

        console.error(
            "AI explanation error:",
            error
        );

        const summaryElement =
            document.getElementById(
                "aiExplanationSummary"
            );

        if (summaryElement) {
            summaryElement.textContent =
                "Unable to load AI explanation.";
        }

    }
}
async function loadEarlyWarning() {

    console.log("🚨 loadEarlyWarning() STARTED");

    const mainLocation = getSelectedLocation();

    console.log(
        "🚨 Early warning location:",
        mainLocation
    );

    try {

        const url =
            `/api/predict?location=${encodeURIComponent(mainLocation)}`;

        console.log(
            "🚨 Calling API:",
            url
        );

        const response = await fetch(url);

        console.log(
            "🚨 API status:",
            response.status
        );

        if (!response.ok) {
            throw new Error(
                `API returned ${response.status}`
            );
        }

        const data = await response.json();

        console.log(
            "🚨 Early warning API response:",
            data
        );


        /* ===============================
           GET RISK DATA
           =============================== */

        const riskLevel = String(
            data.risk_level ||
            data.risk ||
            "LOW"
        ).toUpperCase();

        let probability = Number(
            data.risk_probability ??
            data.probability ??
            0
        );

        if (probability <= 1) {
            probability = probability * 100;
        }

        probability = Math.max(
            0,
            Math.min(100, probability)
        );


        /* ===============================
           GET WEATHER DATA
           =============================== */

        const weather = data.weather || {};

        const temperature =
            weather.temperature ??
            weather.temperature_2m ??
            data.temperature ??
            "--";

        const humidity =
            weather.humidity ??
            weather.relative_humidity_2m ??
            data.humidity ??
            "--";

        const rainfall =
            weather.rainfall ??
            weather.rain ??
            weather.precipitation ??
            data.rainfall ??
            "--";

        const timestamp =
            weather.timestamp ??
            data.timestamp ??
            new Date().toLocaleString();


        /* ===============================
           GET HTML ELEMENTS
           =============================== */

        const card =
            document.getElementById(
                "earlyWarningCard"
            );

        const location =
            document.getElementById(
                "warningLocation"
            );

        const badge =
            document.getElementById(
                "warningStatusBadge"
            );

        const icon =
            document.getElementById(
                "warningIcon"
            );

        const level =
            document.getElementById(
                "warningRiskLevel"
            );

        const message =
            document.getElementById(
                "warningMessage"
            );

        const probabilityElement =
            document.getElementById(
                "warningProbability"
            );

        const temperatureElement =
            document.getElementById(
                "warningTemperature"
            );

        const humidityElement =
            document.getElementById(
                "warningHumidity"
            );

        const rainfallElement =
            document.getElementById(
                "warningRainfall"
            );

        const action =
            document.getElementById(
                "warningAction"
            );

        const timestampElement =
            document.getElementById(
                "warningTimestamp"
            );


        /* ===============================
           LOCATION
           =============================== */

        if (location) {
            location.textContent =
                `📍 ${mainLocation}`;
        }


        /* ===============================
           RISK CONTENT
           =============================== */

        let riskIcon = "🟢";

        let riskMessage =
            "Weather conditions are currently stable.";

        let recommendedAction =
            "Normal activities may continue while monitoring future weather updates.";


        if (riskLevel === "HIGH") {

            riskIcon = "🔴";

            riskMessage =
                "Severe weather conditions may develop. Immediate attention is recommended.";

            recommendedAction =
                "Stay alert and monitor official weather updates for further changes.";

        }
        else if (riskLevel === "MODERATE") {

            riskIcon = "🟠";

            riskMessage =
                "Weather conditions show elevated risk. Continue monitoring the situation.";

            recommendedAction =
                "Exercise caution and monitor updated weather information.";

        }
        else {

            riskIcon = "🟢";

            riskMessage =
                "Weather conditions are currently within a lower-risk range.";

            recommendedAction =
                "Normal activities may continue while monitoring future weather updates.";
        }


        /* ===============================
           UPDATE RISK CARD
           =============================== */

        if (card) {

            card.classList.remove(
                "warning-high",
                "warning-moderate",
                "warning-low"
            );

            card.classList.add(
                `warning-${riskLevel.toLowerCase()}`
            );
        }


        if (icon) {
            icon.textContent = riskIcon;
        }

        if (level) {
            level.textContent =
                `${riskLevel} RISK`;
        }

        if (badge) {
            badge.textContent =
                riskLevel;
        }

        if (message) {
            message.textContent =
                riskMessage;
        }

        if (action) {
            action.textContent =
                recommendedAction;
        }

        if (probabilityElement) {
            probabilityElement.textContent =
                `${probability.toFixed(2)}%`;
        }

        if (temperatureElement) {
            temperatureElement.textContent =
                `${temperature}°C`;
        }

        if (humidityElement) {
            humidityElement.textContent =
                `${humidity}%`;
        }

        if (rainfallElement) {
            rainfallElement.textContent =
                `${rainfall} mm`;
        }

        if (timestampElement) {
            timestampElement.textContent =
                timestamp;
        }


        console.log(
            "✅ EARLY WARNING UPDATED SUCCESSFULLY"
        );

    }
    catch (error) {

        console.error(
            "❌ EARLY WARNING ERROR:",
            error
        );

        const level =
            document.getElementById(
                "warningRiskLevel"
            );

        const message =
            document.getElementById(
                "warningMessage"
            );

        if (level) {
            level.textContent =
                "UNAVAILABLE";
        }

        if (message) {
            message.textContent =
                "Unable to retrieve the current risk assessment.";
        }
    }
}
/* =========================================================
   WEATHER & RISK ANALYTICS
   ========================================================= */

let temperatureChartInstance = null;
let humidityChartInstance = null;
let rainfallChartInstance = null;
let windChartInstance = null;


async function loadWeatherAnalytics() {

    console.log("📊 Loading Weather Analytics...");

    const mainLocation = getSelectedLocation();

    try {

        const response = await fetch(
            `/api/local-weather/${encodeURIComponent(mainLocation)}`
        );

        if (!response.ok) {
            throw new Error(
                `Analytics API failed: ${response.status}`
            );
        }

        const data = await response.json();

        console.log(
            "📊 Analytics data:",
            data
        );


        /* ==========================================
           NORMALIZE DATA
           ========================================== */

        let weatherRows = [];

        if (Array.isArray(data)) {

            weatherRows = data;

        } else if (Array.isArray(data.data)) {

            weatherRows = data.data;

        } else if (Array.isArray(data.weather)) {

            weatherRows = data.weather;

        } else if (Array.isArray(data.local_weather)) {

            weatherRows = data.local_weather;
        }


        /*
         * If the endpoint returned no array,
         * use the already-loaded local weather data.
         */

        if (
            weatherRows.length === 0 &&
            Array.isArray(localWeatherData)
        ) {

            weatherRows =
                localWeatherData.filter(
                    row =>
                        String(
                            row.main_location ||
                            row.location ||
                            ""
                        ).toLowerCase() ===
                        String(mainLocation).toLowerCase()
                );
        }


        console.log(
            "📊 Analytics rows:",
            weatherRows.length
        );


        /* ==========================================
           UPDATE LOCATION
           ========================================== */

        const analyticsLocation =
            document.getElementById(
                "analyticsLocation"
            );

        if (analyticsLocation) {

            analyticsLocation.textContent =
                `📍 ${mainLocation}`;
        }


        /* ==========================================
           SORT BY TIMESTAMP
           ========================================== */

        weatherRows.sort(
            (a, b) =>
                new Date(
                    a.timestamp || 0
                ) -
                new Date(
                    b.timestamp || 0
                )
        );


        /* ==========================================
           TAKE RECENT DATA
           ========================================== */

        const recentRows =
            weatherRows.slice(-20);


        const labels =
            recentRows.map(
                row => formatAnalyticsTime(
                    row.timestamp
                )
            );


        const temperatures =
            recentRows.map(
                row => Number(
                    row.temperature ??
                    row.temperature_2m ??
                    0
                )
            );


        const humidities =
            recentRows.map(
                row => Number(
                    row.humidity ??
                    row.relative_humidity_2m ??
                    0
                )
            );


        const rainfall =
            recentRows.map(
                row => Number(
                    row.rainfall ??
                    row.rain ??
                    row.precipitation ??
                    0
                )
            );


        const wind =
            recentRows.map(
                row => Number(
                    row.wind_speed ??
                    row.wind_speed_10m ??
                    0
                )
            );


        /* ==========================================
           CURRENT VALUES
           ========================================== */

        const latest =
            recentRows.length > 0
                ? recentRows[recentRows.length - 1]
                : null;


        if (latest) {

            const temperature =
                latest.temperature ??
                latest.temperature_2m ??
                "--";

            const humidity =
                latest.humidity ??
                latest.relative_humidity_2m ??
                "--";

            const rain =
                latest.rainfall ??
                latest.rain ??
                latest.precipitation ??
                "--";

            const windSpeed =
                latest.wind_speed ??
                latest.wind_speed_10m ??
                "--";


            document.getElementById(
                "analyticsTemperature"
            ).textContent =
                `${temperature}°C`;


            document.getElementById(
                "analyticsHumidity"
            ).textContent =
                `${humidity}%`;


            document.getElementById(
                "analyticsRainfall"
            ).textContent =
                `${rain} mm`;


            document.getElementById(
                "analyticsWind"
            ).textContent =
                `${windSpeed} km/h`;
        }


        /* ==========================================
           DRAW CHARTS
           ========================================== */

        if (
            typeof Chart === "undefined"
        ) {

            console.error(
                "Chart.js is not loaded."
            );

            return;
        }


        createAnalyticsChart(
            "temperatureChart",
            "Temperature (°C)",
            labels,
            temperatures,
            temperatureChartInstance,
            chart => {
                temperatureChartInstance =
                    chart;
            }
        );


        createAnalyticsChart(
            "humidityChart",
            "Humidity (%)",
            labels,
            humidities,
            humidityChartInstance,
            chart => {
                humidityChartInstance =
                    chart;
            }
        );


        createAnalyticsChart(
            "rainfallChart",
            "Rainfall (mm)",
            labels,
            rainfall,
            rainfallChartInstance,
            chart => {
                rainfallChartInstance =
                    chart;
            }
        );


        createAnalyticsChart(
            "windChart",
            "Wind Speed",
            labels,
            wind,
            windChartInstance,
            chart => {
                windChartInstance =
                    chart;
            }
        );


        /* ==========================================
           LOAD AI RISK
           ========================================== */

        const predictionResponse =
            await fetch(
                `/api/predict?location=${encodeURIComponent(mainLocation)}`
            );


        if (predictionResponse.ok) {

            const prediction =
                await predictionResponse.json();

            let riskProbability =
                Number(
                    prediction.risk_probability ??
                    prediction.probability ??
                    0
                );


            if (riskProbability <= 1) {
                riskProbability *= 100;
            }


            riskProbability =
                Math.max(
                    0,
                    Math.min(
                        100,
                        riskProbability
                    )
                );


            const riskElement =
                document.getElementById(
                    "analyticsRiskProbability"
                );

            const riskFill =
                document.getElementById(
                    "riskProbabilityFill"
                );


            if (riskElement) {

                riskElement.textContent =
                    `${riskProbability.toFixed(2)}%`;
            }


            if (riskFill) {

                riskFill.style.width =
                    `${riskProbability}%`;
            }
        }


        console.log(
            "✅ Weather Analytics loaded"
        );

    }
    catch (error) {

        console.error(
            "❌ Weather Analytics error:",
            error
        );
    }
}
function formatAnalyticsTime(timestamp) {

    if (!timestamp) {
        return "--";
    }

    const date =
        new Date(timestamp);

    if (isNaN(date.getTime())) {
        return "--";
    }

    return date.toLocaleTimeString(
        [],
        {
            hour: "2-digit",
            minute: "2-digit"
        }
    );
}


function createAnalyticsChart(
    canvasId,
    label,
    labels,
    values,
    oldChart,
    saveChart
) {

    const canvas =
        document.getElementById(canvasId);

    if (!canvas) {
        console.warn(
            `Canvas not found: ${canvasId}`
        );
        return;
    }


    if (oldChart) {
        oldChart.destroy();
    }


    const chart =
        new Chart(
            canvas.getContext("2d"),
            {
                type: "line",

                data: {

                    labels: labels,

                    datasets: [

                        {
                            label: label,

                            data: values,

                            tension: 0.3,

                            fill: true,

                            pointRadius: 3,

                            pointHoverRadius: 6
                        }

                    ]
                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    interaction: {
                        mode: "index",
                        intersect: false
                    },

                    plugins: {

                        legend: {
                            display: false
                        }
                    },

                    scales: {

                        x: {
                            ticks: {
                                maxTicksLimit: 8
                            }
                        },

                        y: {
                            beginAtZero: true
                        }
                    }
                }
            }
        );


    saveChart(chart);
}
/* =========================================================
   HYPER-LOCAL RISK INTELLIGENCE
   ========================================================= */

async function loadHyperlocalIntelligence() {

    console.log(
        "📍 Loading Hyper-Local Risk Intelligence..."
    );

    const mainLocation =
        getSelectedLocation();

    try {

        const response = await fetch(
            `/api/grid?location=${encodeURIComponent(mainLocation)}`
        );

        if (!response.ok) {

            throw new Error(
                `Grid API failed: ${response.status}`
            );
        }

        const data =
            await response.json();

        console.log(
            "📍 Hyper-local grid data:",
            data
        );


        /* ==========================================
           GET GRID POINTS
           ========================================== */

        const points =
            data.grid_points ||
            data.points ||
            data.grid ||
            [];


        if (!Array.isArray(points) ||
            points.length === 0) {

            console.warn(
                "No hyper-local grid points found."
            );

            return;
        }


        /* ==========================================
           UPDATE LOCATION
           ========================================== */

        const locationElement =
            document.getElementById(
                "hyperlocalLocation"
            );

        if (locationElement) {

            locationElement.textContent =
                `📍 ${mainLocation}`;
        }


        /* ==========================================
           NORMALIZE RISK VALUES
           ========================================== */

        const normalizedPoints =
            points.map(point => {

                let probability =
                    Number(
                        point.risk_probability ??
                        point.probability ??
                        point.risk_score ??
                        0
                    );


                if (probability <= 1) {

                    probability *= 100;
                }


                probability =
                    Math.max(
                        0,
                        Math.min(
                            100,
                            probability
                        )
                    );


                const risk =
                    String(
                        point.risk_level ??
                        point.risk ??
                        "LOW"
                    ).toUpperCase();


                const area =
                    point.local_area ??
                    point.area ??
                    point.location ??
                    point.name ??
                    "Unknown Area";


                return {
                    ...point,
                    area,
                    risk,
                    probability
                };

            });


        /* ==========================================
           COUNT RISK LEVELS
           ========================================== */

        const highCount =
            normalizedPoints.filter(
                point =>
                    point.risk === "HIGH"
            ).length;


        const moderateCount =
            normalizedPoints.filter(
                point =>
                    point.risk === "MODERATE"
            ).length;


        const lowCount =
            normalizedPoints.filter(
                point =>
                    point.risk === "LOW"
            ).length;


        document.getElementById(
            "highRiskCount"
        ).textContent = highCount;


        document.getElementById(
            "moderateRiskCount"
        ).textContent = moderateCount;


        document.getElementById(
            "lowRiskCount"
        ).textContent = lowCount;


        /* ==========================================
           FIND MOST AFFECTED AREA
           ========================================== */

        const sortedPoints =
            [...normalizedPoints].sort(
                (a, b) =>
                    b.probability -
                    a.probability
            );


        const mostAffected =
            sortedPoints[0];


        if (mostAffected) {

            document.getElementById(
                "affectedAreaName"
            ).textContent =
                mostAffected.area;


            document.getElementById(
                "affectedRiskProbability"
            ).textContent =
                `${mostAffected.probability.toFixed(2)}%`;


            document.getElementById(
                "affectedRiskBadge"
            ).textContent =
                mostAffected.risk;
        }


        /* ==========================================
           AREAS REQUIRING ATTENTION
           ========================================== */

        const attentionPoints =
            normalizedPoints
                .filter(
                    point =>
                        point.risk === "HIGH" ||
                        point.risk === "MODERATE"
                )
                .sort(
                    (a, b) =>
                        b.probability -
                        a.probability
                );


        const attentionContainer =
            document.getElementById(
                "attentionAreasList"
            );


        const attentionCount =
            document.getElementById(
                "attentionAreaCount"
            );


        if (attentionCount) {

            attentionCount.textContent =
                `${attentionPoints.length} areas`;
        }


        if (attentionContainer) {

            if (
                attentionPoints.length === 0
            ) {

                attentionContainer.innerHTML =
                    `
                    <div class="attention-loading">
                        🟢 No areas currently require special attention.
                    </div>
                    `;

            } else {

                attentionContainer.innerHTML =
                    attentionPoints
                        .map(point => {

                            const riskClass =
                                point.risk.toLowerCase();

                            return `
                                <div
                                    class="attention-area ${riskClass}"
                                >

                                    <span
                                        class="attention-area-name"
                                    >
                                        📍 ${point.area}
                                    </span>

                                    <span
                                        class="attention-area-risk"
                                    >
                                        ${point.risk}
                                        ·
                                        ${point.probability.toFixed(2)}%
                                    </span>

                                </div>
                            `;

                        })
                        .join("");
            }
        }


        console.log(
            "✅ Hyper-Local Intelligence loaded:",
            {
                location: mainLocation,
                high: highCount,
                moderate: moderateCount,
                low: lowCount
            }
        );

    }
    catch (error) {

        console.error(
            "❌ Hyper-local intelligence error:",
            error
        );
    }
}
// =========================================================
// ALERT HISTORY & NOTIFICATIONS
// =========================================================

let alertHistory = [];


function getAlertRiskClass(riskLevel) {

    const risk = String(riskLevel || "LOW").toUpperCase();

    if (risk === "HIGH") {
        return "high";
    }

    if (risk === "MODERATE") {
        return "moderate";
    }

    return "low";
}


function getAlertIcon(riskLevel) {

    const risk = String(riskLevel || "LOW").toUpperCase();

    if (risk === "HIGH") {
        return "🔴";
    }

    if (risk === "MODERATE") {
        return "🟠";
    }

    return "🟢";
}


function getAlertStatus(riskLevel) {

    const risk = String(riskLevel || "LOW").toUpperCase();

    if (risk === "HIGH") {
        return "ACTIVE";
    }

    if (risk === "MODERATE") {
        return "MONITORING";
    }

    return "NORMAL";
}


function getAlertMessage(riskLevel) {

    const risk = String(riskLevel || "LOW").toUpperCase();

    if (risk === "HIGH") {
        return "Severe weather conditions detected. Immediate attention recommended.";
    }

    if (risk === "MODERATE") {
        return "Weather conditions require monitoring. Stay alert for changes.";
    }

    return "Weather conditions are currently stable.";
}


function formatAlertTime(timestamp) {

    if (!timestamp) {
        return new Date().toLocaleString();
    }

    const date = new Date(timestamp);

    if (isNaN(date.getTime())) {
        return String(timestamp);
    }

    return date.toLocaleString();
}


async function loadAlertHistory() {

    console.log("Loading Alert History...");

    const location = getSelectedLocation();

    console.log(
        "Alert History location:",
        location
    );


    const locationLabel =
        document.getElementById(
            "alertHistoryLocation"
        );

    const currentLocation =
        document.getElementById(
            "currentAlertLocation"
        );

    if (locationLabel) {
        locationLabel.textContent = location;
    }

    if (currentLocation) {
        currentLocation.textContent = location;
    }


    try {

        const response = await fetch(
            `/api/predict?location=${encodeURIComponent(location)}&t=${Date.now()}`
        );


        if (!response.ok) {

            throw new Error(
                `Prediction API returned ${response.status}`
            );

        }


        const data = await response.json();

        console.log(
            "Alert prediction data:",
            data
        );


        const riskLevel = String(
            data.risk_level ||
            data.risk ||
            data.prediction ||
            "LOW"
        ).toUpperCase();


        let probability =
            data.risk_probability ??
            data.probability ??
            data.risk_score ??
            0;


        probability = Number(probability);

        if (
            !isNaN(probability) &&
            probability <= 1
        ) {
            probability *= 100;
        }


        probability = Math.max(
            0,
            Math.min(100, probability)
        );


        const weather =
            data.weather || {};


        const timestamp =
            weather.timestamp ||
            data.timestamp ||
            new Date().toISOString();


        const message =
            data.warning ||
            data.warning_message ||
            getAlertMessage(riskLevel);


        // -----------------------------------------
        // Current Alert
        // -----------------------------------------

        const riskElement =
            document.getElementById(
                "currentAlertRisk"
            );

        const messageElement =
            document.getElementById(
                "currentAlertMessage"
            );

        const probabilityElement =
            document.getElementById(
                "currentAlertProbability"
            );

        const iconElement =
            document.getElementById(
                "currentAlertIcon"
            );

        const statusElement =
            document.getElementById(
                "currentAlertStatus"
            );

        const timestampElement =
            document.getElementById(
                "currentAlertTimestamp"
            );


        if (riskElement) {
            riskElement.textContent =
                riskLevel;
        }

        if (messageElement) {
            messageElement.textContent =
                message;
        }

        if (probabilityElement) {
            probabilityElement.textContent =
                `${probability.toFixed(1)}%`;
        }

        if (iconElement) {
            iconElement.textContent =
                getAlertIcon(riskLevel);
        }

        if (statusElement) {
            statusElement.textContent =
                getAlertStatus(riskLevel);
        }

        if (timestampElement) {
            timestampElement.textContent =
                formatAlertTime(timestamp);
        }


        // -----------------------------------------
        // Add current alert to history
        // -----------------------------------------

        const alertRecord = {

            location: location,

            risk: riskLevel,

            probability: probability,

            message: message,

            timestamp: timestamp

        };


        alertHistory.unshift(
            alertRecord
        );


        // Keep only latest 10 alerts

        alertHistory =
            alertHistory.slice(0, 10);


        renderAlertHistory();


        console.log(
            "Alert History loaded successfully."
        );


    } catch (error) {

        console.error(
            "Alert History error:",
            error
        );


        const messageElement =
            document.getElementById(
                "currentAlertMessage"
            );

        const riskElement =
            document.getElementById(
                "currentAlertRisk"
            );

        const statusElement =
            document.getElementById(
                "currentAlertStatus"
            );

        const iconElement =
            document.getElementById(
                "currentAlertIcon"
            );


        if (riskElement) {
            riskElement.textContent =
                "DATA UNAVAILABLE";
        }

        if (statusElement) {
            statusElement.textContent =
                "OFFLINE";
        }

        if (iconElement) {
            iconElement.textContent =
                "⚠️";
        }

        if (messageElement) {
            messageElement.textContent =
                "Live weather service is temporarily unavailable. The dashboard will retry automatically.";
        }

    }

}


function renderAlertHistory() {

    const container =
        document.getElementById(
            "alertHistoryList"
        );


    if (!container) {
        return;
    }


    const activeCount =
        document.getElementById(
            "activeAlertCount"
        );

    const monitoringCount =
        document.getElementById(
            "monitoringAlertCount"
        );

    const normalCount =
        document.getElementById(
            "normalAlertCount"
        );

    const totalCount =
        document.getElementById(
            "alertHistoryCount"
        );


    let active = 0;
    let monitoring = 0;
    let normal = 0;


    alertHistory.forEach(
        alert => {

            if (alert.risk === "HIGH") {
                active++;
            }
            else if (
                alert.risk === "MODERATE"
            ) {
                monitoring++;
            }
            else {
                normal++;
            }

        }
    );


    if (activeCount) {
        activeCount.textContent =
            active;
    }

    if (monitoringCount) {
        monitoringCount.textContent =
            monitoring;
    }

    if (normalCount) {
        normalCount.textContent =
            normal;
    }

    if (totalCount) {
        totalCount.textContent =
            `${alertHistory.length} alerts`;
    }


    if (alertHistory.length === 0) {

        container.innerHTML = `
            <div class="alert-history-loading">
                No alerts recorded yet.
            </div>
        `;

        return;
    }


    container.innerHTML =
        alertHistory.map(
            alert => {

                const riskClass =
                    getAlertRiskClass(
                        alert.risk
                    );

                const icon =
                    getAlertIcon(
                        alert.risk
                    );


                return `
                    <div class="alert-history-item alert-history-${riskClass}">

                        <div class="alert-history-icon">
                            ${icon}
                        </div>

                        <div class="alert-history-info">

                            <strong>
                                ${alert.location}
                            </strong>

                            <span>
                                ${formatAlertTime(alert.timestamp)}
                            </span>

                        </div>

                        <div class="alert-history-risk">

                            ${alert.risk}

                        </div>

                        <div class="alert-history-probability">

                            ${Number(alert.probability).toFixed(1)}%

                        </div>

                    </div>
                `;

            }
        ).join("");

}
// ================= REAL-TIME ALERT NOTIFICATION =================

let realtimeAlertVisible = false;

function showRealtimeAlert(riskLevel, location, probability) {

    const notification =
        document.getElementById("realtimeAlertNotification");

    const icon =
        document.getElementById("realtimeAlertIcon");

    const title =
        document.getElementById("realtimeAlertTitle");

    const message =
        document.getElementById("realtimeAlertMessage");

    if (!notification || !icon || !title || !message) {
        console.warn(
            "Real-time alert elements not found."
        );
        return;
    }

    const risk = String(
        riskLevel || "LOW"
    ).toUpperCase();

    notification.classList.remove(
        "high",
        "moderate",
        "low"
    );

    if (risk === "HIGH") {

        notification.classList.add("high");

        icon.textContent = "🚨";

        title.textContent =
            `HIGH RISK ALERT — ${location}`;

        message.textContent =
            `Severe weather risk detected. AI probability: ${probability.toFixed(1)}%. Immediate attention recommended.`;

    }

    else if (risk === "MODERATE") {

        notification.classList.add("moderate");

        icon.textContent = "⚠️";

        title.textContent =
            `MODERATE RISK — ${location}`;

        message.textContent =
            `Weather conditions require monitoring. AI probability: ${probability.toFixed(1)}%.`;

    }

    else {

        notification.classList.add("low");

        icon.textContent = "✅";

        title.textContent =
            `NORMAL CONDITIONS — ${location}`;

        message.textContent =
            `Weather conditions are currently stable. AI probability: ${probability.toFixed(1)}%.`;

    }

    notification.style.display = "flex";

    realtimeAlertVisible = true;
}


function hideRealtimeAlert() {

    const notification =
        document.getElementById(
            "realtimeAlertNotification"
        );

    if (notification) {

        notification.style.display = "none";

    }

    realtimeAlertVisible = false;
}


function setupRealtimeAlertClose() {

    const closeButton =
        document.getElementById(
            "closeRealtimeAlert"
        );

    if (!closeButton) {
        return;
    }

    closeButton.addEventListener(
        "click",
        function () {

            hideRealtimeAlert();

        }
    );
}
async function loadRealtimeAlert() {

    console.log(
        "Loading real-time alert..."
    );

    const location =
        getSelectedLocation();

    try {

        const response = await fetch(
            `/api/predict?location=${encodeURIComponent(location)}&t=${Date.now()}`
        );

        if (!response.ok) {

            throw new Error(
                `Prediction API returned ${response.status}`
            );

        }

        const data =
            await response.json();

        const riskLevel =
            String(
                data.risk_level ||
                data.risk ||
                data.prediction ||
                "LOW"
            ).toUpperCase();

        let probability =
            data.risk_probability ??
            data.probability ??
            data.risk_score ??
            0;

        probability =
            Number(probability);

        if (
            !isNaN(probability) &&
            probability <= 1
        ) {

            probability *= 100;

        }

        probability =
            Math.max(
                0,
                Math.min(
                    100,
                    probability
                )
            );

        showRealtimeAlert(
            riskLevel,
            location,
            probability
        );

        console.log(
            "Real-time alert:",
            riskLevel,
            probability
        );

    }

    catch (error) {

        console.error(
            "Real-time alert error:",
            error
        );

    }
}
// =========================================================
// DASHBOARD SUMMARY & STATISTICS
// =========================================================

async function loadDashboardSummary() {

    console.log("Loading Dashboard Summary...");

    const location = getSelectedLocation();

    try {

        const response = await fetch(
            `/api/grid?location=${encodeURIComponent(location)}&t=${Date.now()}`
        );

        if (!response.ok) {

            throw new Error(
                `Grid API returned ${response.status}`
            );

        }

        const data = await response.json();

        const points =
            data.grid_points ||
            data.points ||
            data.grid ||
            [];

        console.log(
            "Dashboard Summary points:",
            points
        );


        // -------------------------------------------------
        // UPDATE LOCATION
        // -------------------------------------------------

        const locationElement =
            document.getElementById(
                "summaryLocation"
            );

        if (locationElement) {

            locationElement.textContent =
                location;

        }


        // -------------------------------------------------
        // EMPTY DATA CHECK
        // -------------------------------------------------

        if (!Array.isArray(points) ||
            points.length === 0) {

            console.warn(
                "No grid points available for summary."
            );

            return;

        }


        // -------------------------------------------------
        // PROCESS RISK DATA
        // -------------------------------------------------

        let highCount = 0;

        let moderateCount = 0;

        let lowCount = 0;

        let mostAffected = null;


        points.forEach(point => {

            const riskLevel =
                String(
                    point.risk_level ||
                    point.risk ||
                    "LOW"
                ).toUpperCase();


            let probability =
                point.risk_probability ??
                point.probability ??
                point.risk_score ??
                0;


            probability =
                Number(probability);


            if (!isNaN(probability) &&
                probability <= 1) {

                probability *= 100;

            }


            probability =
                Math.max(
                    0,
                    Math.min(
                        100,
                        probability
                    )
                );


            // Count risk levels

            if (riskLevel === "HIGH") {

                highCount++;

            }

            else if (
                riskLevel === "MODERATE"
            ) {

                moderateCount++;

            }

            else {

                lowCount++;

            }


            // Find highest probability

            if (
                !mostAffected ||
                probability >
                mostAffected.probability
            ) {

                mostAffected = {

                    area:
                        point.local_area ||
                        point.area ||
                        point.location ||
                        point.name ||
                        "Unknown Area",

                    risk:
                        riskLevel,

                    probability:
                        probability

                };

            }

        });


        // -------------------------------------------------
        // UPDATE COUNTS
        // -------------------------------------------------

        const highElement =
            document.getElementById(
                "summaryHighCount"
            );

        const moderateElement =
            document.getElementById(
                "summaryModerateCount"
            );

        const lowElement =
            document.getElementById(
                "summaryLowCount"
            );

        const totalElement =
            document.getElementById(
                "summaryTotalCount"
            );


        if (highElement) {

            highElement.textContent =
                highCount;

        }


        if (moderateElement) {

            moderateElement.textContent =
                moderateCount;

        }


        if (lowElement) {

            lowElement.textContent =
                lowCount;

        }


        if (totalElement) {

            totalElement.textContent =
                points.length;

        }


        // -------------------------------------------------
        // MOST AFFECTED AREA
        // -------------------------------------------------

        if (mostAffected) {

            const areaElement =
                document.getElementById(
                    "summaryAffectedArea"
                );

            const probabilityElement =
                document.getElementById(
                    "summaryAffectedProbability"
                );

            const riskElement =
                document.getElementById(
                    "summaryAffectedRisk"
                );


            if (areaElement) {

                areaElement.textContent =
                    mostAffected.area;

            }


            if (probabilityElement) {

                probabilityElement.textContent =
                    `${mostAffected.probability.toFixed(1)}%`;

            }


            if (riskElement) {

                riskElement.textContent =
                    mostAffected.risk;

            }

        }


        // -------------------------------------------------
        // OVERALL AI ASSESSMENT
        // -------------------------------------------------

        let overallRisk = "LOW";

        let overallIcon = "🟢";

        let overallMessage =
            "Weather conditions are currently stable across the monitored areas.";


        if (highCount > 0) {

            overallRisk = "HIGH";

            overallIcon = "🔴";

            overallMessage =
                `${highCount} monitored area(s) currently show HIGH weather risk. Immediate attention is recommended.`;

        }

        else if (moderateCount > 0) {

            overallRisk = "MODERATE";

            overallIcon = "🟠";

            overallMessage =
                `${moderateCount} monitored area(s) require weather monitoring. Stay alert for changing conditions.`;

        }


        const aiRiskElement =
            document.getElementById(
                "summaryAIRisk"
            );

        const aiIconElement =
            document.getElementById(
                "summaryAIIcon"
            );

        const aiMessageElement =
            document.getElementById(
                "summaryAIMessage"
            );


        if (aiRiskElement) {

            aiRiskElement.textContent =
                overallRisk;

        }


        if (aiIconElement) {

            aiIconElement.textContent =
                overallIcon;

        }


        if (aiMessageElement) {

            aiMessageElement.textContent =
                overallMessage;

        }


        console.log(
            "Dashboard Summary loaded:",
            {
                location,
                highCount,
                moderateCount,
                lowCount,
                total: points.length
            }
        );

    }

    catch (error) {

        console.error(
            "Dashboard Summary error:",
            error
        );

    }

}
// =========================================================
// AI MODEL INTELLIGENCE
// =========================================================

function loadAIModelIntelligence() {

    console.log(
        "Loading AI Model Intelligence..."
    );


    const location =
        getSelectedLocation();


    const locationElement =
        document.getElementById(
            "modelLocation"
        );


    if (locationElement) {

        locationElement.textContent =
            location;

    }


    console.log(
        "AI Model:",
        "Random Forest Classifier"
    );

    console.log(
        "Training observations:",
        744
    );

    console.log(
        "Features:",
        26
    );

    console.log(
        "Accuracy:",
        "98.66%"
    );

}
