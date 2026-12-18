import streamlit as st
import requests
import folium
import html
import time
from datetime import datetime
from streamlit_folium import st_folium
from streamlit_autorefresh import st_autorefresh


# --------------------------------
# FLIGHT4CON AVIATION DASHBOARD STYLE
# --------------------------------

st.markdown("""
<style>

/* Main dashboard background */
.stApp {
    background-color: #0b1220;
    color: #e6edf7;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}

/* Headings */
h1, h2, h3 {
    color: #e6edf7 !important;
    letter-spacing: 0.5px;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: #142238;
    border: 1px solid #23415f;
    border-radius: 10px;
    padding: 16px;
}

/* Metric values */
div[data-testid="stMetricValue"] {
    color: #00d9ff;
}

/* Information and success panels */
div[data-testid="stAlert"] {
    border-radius: 8px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #101b2d;
    border-right: 1px solid #23415f;
}

/* Data table */
div[data-testid="stDataFrame"] {
    border: 1px solid #23415f;
    border-radius: 10px;
    overflow: hidden;
}

/* Expand dashboard to use available screen width */
[data-testid="stMainBlockContainer"] {
    max-width: 100% !important;
    width: 100% !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Make radar map fill its available column */
[data-testid="stIFrame"] {
    width: 100% !important;
}

</style>
""", unsafe_allow_html=True)



# ----------------------------------
# FLIGHT4CON IDENTIFICATION DATABASE
# ----------------------------------


AIRLINE_CODES = {
    # Major U.S. airlines
    "SWA": "Southwest Airlines",
    "AAL": "American Airlines",
    "DAL": "Delta Air Lines",
    "UAL": "United Airlines",
    "JBU": "JetBlue Airways",
    "FFT": "Frontier Airlines",
    "NKS": "Spirit Airlines",
    "AAY": "Allegiant Air",
    "ASA": "Alaska Airlines",
    "HAL": "Hawaiian Airlines",

    # Regional airline operators
    "SKW": "SkyWest Airlines",
    "RPA": "Republic Airways",
    "ENY": "Envoy Air",
    "EDV": "Endeavor Air",
    "JIA": "PSA Airlines",
    "ASH": "Mesa Airlines",
    "GJS": "GoJet Airlines",
    "QXE": "Horizon Air",
    "PDT": "Piedmont Airlines",
    "AWI": "Air Wisconsin",
    "UCA": "CommuteAir",
    "LOF": "Trans States Airlines",
    "ASQ": "ExpressJet Airlines",
    "CFS": "Empire Airlines",

    # Cargo and freight operators
    "FDX": "FedEx Express",
    "UPS": "UPS Airlines",
    "GTI": "Atlas Air",
    "CKS": "Kalitta Air",
    "PAC": "Polar Air Cargo",
    "ABX": "ABX Air",

    # Private and business aviation
    "EJA": "NetJets Aviation",
    "EJM": "Executive Jet Management",
    "LXJ": "Flexjet",

    # International airlines
    "ACA": "Air Canada",
    "WJA": "WestJet",
    "AMX": "Aeromexico",
    "BAW": "British Airways",
    "AFR": "Air France",
    "DLH": "Lufthansa",
    "KLM": "KLM Royal Dutch Airlines",
    "SIA": "Singapore Airlines",
}



AIRCRAFT_TYPES = {
    # Airbus narrowbody aircraft
    "A319": "Airbus A319",
    "A320": "Airbus A320",
    "A20N": "Airbus A320neo",
    "A321": "Airbus A321",
    "A21N": "Airbus A321neo",

    # Airbus widebody aircraft
    "A332": "Airbus A330-200",
    "A333": "Airbus A330-300",
    "A339": "Airbus A330-900neo",
    "A359": "Airbus A350-900",
    "A35K": "Airbus A350-1000",
    "A388": "Airbus A380-800",

    # Airbus A220
    "BCS1": "Airbus A220-100",
    "BCS3": "Airbus A220-300",

    # Boeing 737 family
    "B737": "Boeing 737-700",
    "B738": "Boeing 737-800",
    "B739": "Boeing 737-900",
    "B38M": "Boeing 737 MAX 8",
    "B39M": "Boeing 737 MAX 9",

    # Boeing widebody and long-range aircraft
    "B752": "Boeing 757-200",
    "B753": "Boeing 757-300",
    "B762": "Boeing 767-200",
    "B763": "Boeing 767-300",
    "B764": "Boeing 767-400",
    "B772": "Boeing 777-200",
    "B77L": "Boeing 777-200LR",
    "B77W": "Boeing 777-300ER",
    "B744": "Boeing 747-400",
    "B748": "Boeing 747-8",
    "B788": "Boeing 787-8",
    "B789": "Boeing 787-9",
    "B78X": "Boeing 787-10",

    # Embraer regional aircraft
    "E135": "Embraer ERJ-135",
    "E145": "Embraer ERJ-145",
    "E170": "Embraer 170",
    "E75S": "Embraer 175 (Short Wing)",
    "E75L": "Embraer 175 (Long Wing)",
    "E190": "Embraer 190",
    "E195": "Embraer 195",

    # Bombardier CRJ regional aircraft
    "CRJ1": "Bombardier CRJ-100",
    "CRJ2": "Bombardier CRJ-200",
    "CRJ7": "Bombardier CRJ-700",
    "CRJ9": "Bombardier CRJ-900",
    "CRJX": "Bombardier CRJ-1000",

    # Turboprop aircraft
    "DH8D": "De Havilland Dash 8-400",
    "AT72": "ATR 72",
    "AT76": "ATR 72-600",
    "C208": "Cessna 208 Caravan",

    # General aviation aircraft
    "C150": "Cessna 150",
    "C152": "Cessna 152",
    "C172": "Cessna 172 Skyhawk",
    "C182": "Cessna 182 Skylane",
    "C206": "Cessna 206 Stationair",
    "C210": "Cessna 210 Centurion",
    "P28A": "Piper PA-28",

    # Business jets
    "C25B": "Cessna Citation CJ3",
    "C25C": "Cessna Citation CJ4",
    "C56X": "Cessna Citation Excel / XLS",
    "CL30": "Bombardier Challenger 300",
    "GLF5": "Gulfstream G550",
    "GLF6": "Gulfstream G650",
    "E55P": "Embraer Phenom 300",
    "E550": "Embraer Legacy 500 / Praetor 600",
    "PC12": "Pilatus PC-12",
}


def identify_airline(callsign):
    """Estimate airline from an ICAO callsign prefix."""

    prefix = callsign[:3].upper()

    return AIRLINE_CODES.get(
        prefix,
        "Unknown operator"
    )


def identify_aircraft(type_code):
    """Translate aircraft type codes into model names."""

    return AIRCRAFT_TYPES.get(
        type_code.upper(),
        "Model not yet identified"
    )


# ----------------------------------
# FLIGHT4CON - AIRCRAFT RADAR
# ----------------------------------

st.set_page_config(
    page_title="Flight4Con Radar",
    page_icon="✈️",
    layout="wide"
)


# ----------------------------------
# FLIGHT4CON LOCATION DATABASE
# ----------------------------------

LOCATION_PRESETS = {
    "Garland / Rowlett, TX": (32.9126, -96.6389),
    "Dallas/Fort Worth Airport": (32.8998, -97.0403),
    "Albuquerque, NM": (35.0402, -106.6090),
    "Chicago, IL": (41.8781, -87.6298),
}

# ----------------------------------
# LOCATION SETTINGS
# ----------------------------------


# Choose Flight4Con display mode
display_mode = st.sidebar.radio(
    "Display Mode",
    ["Radar Mode", "Clock Mode"],
    index=0
)

st.sidebar.header("Radar Settings")
st.sidebar.subheader("Tracking Location")

location_choice = st.sidebar.selectbox(
    "Choose a location",
    options=list(LOCATION_PRESETS.keys()) + [
        "Custom Coordinates"
    ],
    index=0
)

if location_choice == "Custom Coordinates":

    radar_latitude = st.sidebar.number_input(
        "Latitude",
        min_value=-90.0,
        max_value=90.0,
        value=32.9126,
        format="%.4f"
    )

    radar_longitude = st.sidebar.number_input(
        "Longitude",
        min_value=-180.0,
        max_value=180.0,
        value=-96.6389,
        format="%.4f"
    )

else:

    radar_latitude, radar_longitude = (
        LOCATION_PRESETS[location_choice]
    )

st.sidebar.caption(
    f"Radar center: {radar_latitude:.4f}, "
    f"{radar_longitude:.4f}"
)



if display_mode == "Radar Mode":
    st.title("✈️ Flight4Con - Live Aircraft Radar")
    st.caption(
        f"Aircraft tracking | {location_choice}"
    )



tracking_radius = st.sidebar.slider(
    "Tracking Range (nautical miles)",
    min_value=10,
    max_value=150,
    value=50,
    step=10
)

refresh_interval = st.sidebar.slider(
    "Refresh Interval (seconds)",
    min_value=120,
    max_value=600,
    value=240,
    step=60
)
# Aircraft trail display setting
show_trails = st.sidebar.checkbox(
    "Show Aircraft Movement Trails",
    value=True
)
# Clear recorded aircraft trails
if st.sidebar.button("Clear Trail History"):
    st.session_state.aircraft_tracks = {}
    st.rerun()

# Automatically refresh the application
st_autorefresh(
    interval=refresh_interval * 1000,
    key="aircraft_refresh"
)

# ----------------------------------
# GET AIRCRAFT DATA
# ----------------------------------



@st.cache_data(ttl=90)
def get_aircraft(latitude, longitude, radius):

    api_url = (
        f"https://api.adsb.lol/v2/point/"
        f"{latitude}/{longitude}/{radius}"
    )

    try:
        response = requests.get(
            api_url,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return data.get("ac", [])

    except requests.exceptions.RequestException as error:

        st.error(
            f"Aircraft API connection failed: {error}"
        )

        return []



# ----------------------------------
# DISPLAY AIRCRAFT
# ----------------------------------

aircraft = get_aircraft(
    radar_latitude,
    radar_longitude,
    tracking_radius
)


# Create the interactive map
radar_map = folium.Map(
    location=[radar_latitude, radar_longitude],
    zoom_start=10,
    tiles="OpenStreetMap"
)

# Draw the tracking boundary
folium.Circle(
    location=[radar_latitude, radar_longitude],
    radius=tracking_radius * 1852,
    color="cyan",
    fill=True,
    fill_opacity=0.05,
    tooltip=f"Tracking range: {tracking_radius} NM"
).add_to(radar_map)

# Mark the radar's center
folium.Marker(
    location=[radar_latitude, radar_longitude],
    tooltip=f"{location_choice} Radar Center",
    icon=folium.Icon(
        color="red",
        icon="home",
        prefix="fa"
    )
).add_to(radar_map)

# Aircraft information table
aircraft_list = []
# Remember recent aircraft positions
if "aircraft_tracks" not in st.session_state:
    st.session_state.aircraft_tracks = {}

# Reset trails if the tracking location or range changes
track_settings = (
    radar_latitude,
    radar_longitude,
    tracking_radius
)

if st.session_state.get("track_settings") != track_settings:
    st.session_state.aircraft_tracks = {}
    st.session_state.track_settings = track_settings


# Remove aircraft positions older than 15 minutes
current_time = time.time()
maximum_track_age = 15 * 60

for hex_code in list(st.session_state.aircraft_tracks.keys()):

    recent_positions = [
        position
        for position in st.session_state.aircraft_tracks[hex_code]
        if current_time - position[0] <= maximum_track_age
    ]

    if recent_positions:
        st.session_state.aircraft_tracks[hex_code] = recent_positions
    else:
        del st.session_state.aircraft_tracks[hex_code]


# Add each aircraft to the map
for plane in aircraft:


    latitude = plane.get("lat")
    longitude = plane.get("lon")

    # Skip aircraft without coordinates
    if latitude is None or longitude is None:
        continue

    
    callsign = str(
        plane.get("flight") or "Unknown"
    ).strip()

    # Unique aircraft identification
    hex_code = str(
        plane.get("hex") or "Unknown"
    ).upper()

    squawk = str(
        plane.get("squawk") or "Unknown"
    )
    
    # Save the aircraft's recent positions
    if hex_code != "UNKNOWN":

        track = st.session_state.aircraft_tracks.setdefault(
            hex_code, []
        )

        current_time = time.time()

        # Record a new position only if the aircraft moved
        if (
            not track
            or track[-1][1:] != (latitude, longitude)
        ):
            track.append(
                (current_time, latitude, longitude)
            )

        # Keep only the latest 15 positions
        track = track[-15:]

        st.session_state.aircraft_tracks[hex_code] = track

       
        # Draw only the selected aircraft's movement trail
        if (
            show_trails
            and hex_code == st.session_state.get("selected_aircraft_hex")
            and len(track) >= 2
        ):

            trail_coordinates = [
                [position[1], position[2]]
                for position in track
            ]

            folium.PolyLine(
                locations=trail_coordinates,
                color="#00d9ff",
                weight=3,
                opacity=0.7,
                tooltip=f"{callsign} flight trail"
            ).add_to(radar_map)


    aircraft_type = str(
        plane.get("t") or "Unknown"
    )

    airline_name = identify_airline(callsign)

    aircraft_model = identify_aircraft(
        aircraft_type
    )


    registration = str(
        plane.get("r") or "Unknown"
    )

    altitude = plane.get(
        "alt_baro", "Unknown"
    )

    speed = plane.get(
        "gs", "Unknown"
    )

    heading = plane.get(
        "track", 0
    )

    # Prevent invalid heading values
    try:
        heading = float(heading)
    except (TypeError, ValueError):
        heading = 0

    # Format the aircraft information
    popup_text = f"""
    <b>Flight:</b> {html.escape(callsign)}<br>
    <b>Aircraft:</b> {html.escape(aircraft_type)}<br>
    <b>Registration:</b> {html.escape(registration)}<br>
    <b>Altitude:</b> {html.escape(str(altitude))} ft<br>
    <b>Speed:</b> {html.escape(str(speed))} knots<br>
    <b>Heading:</b> {heading:.0f}°
    """

    # Create a rotating airplane marker
    airplane_icon = folium.DivIcon(
        html=f"""
        <div style="
            font-size: 25px;
            transform: rotate({heading}deg);
            text-shadow: 0 0 5px white;
            color: #00d9ff;
        ">✈</div>
        """,
        icon_size=(30, 30),
        icon_anchor=(15, 15)
    )

    
    folium.Marker(
        location=[latitude, longitude],
        popup=folium.Popup(
            popup_text,
            max_width=250
        ),
        tooltip=f"{callsign} | {aircraft_type}",
        icon=airplane_icon
    ).add_to(radar_map)

    # Save each aircraft's information
    aircraft_list.append({
        "Flight": callsign,
        "ICAO Hex": hex_code,
        "Squawk": squawk,
        "Airline": airline_name,
        "Aircraft": aircraft_type,
        "Aircraft Model": aircraft_model,
        "Registration": registration,
        "Altitude (ft)": str(altitude),
        "Speed (knots)": str(speed),
        "Heading": str(heading),
        "Latitude": latitude,
        "Longitude": longitude,
        "Vertical Speed": str(
            plane.get("baro_rate", "Unknown")
        )
    })


# Count aircraft with recorded movement trails
aircraft_with_trails = sum(
    1 for track in st.session_state.aircraft_tracks.values()
    if len(track) >= 2
)

# Count aircraft with recognizable airline callsigns
recognized_callsigns = sum(
    1 for plane in aircraft_list
    if plane["Airline"] != "Unknown operator"
)


# ----------------------------------
# FLIGHT4CON CLOCK MODE
# ----------------------------------

if display_mode == "Clock Mode":

    
    # Flight4Con Clock Mode

    st.title("✈️ Flight4Con")

    st.caption("PERSONAL AVIATION DASHBOARD")

    st.divider()

    # Update only the digital clock every second
    @st.fragment(run_every="1s")
    def display_live_clock():

        current_datetime = datetime.now()

        st.markdown(
            f"""
            <div style="text-align: center; padding: 35px 0;">
                <div style="
                    font-size: 64px;
                    font-weight: bold;
                    letter-spacing: 4px;
                ">
                    {current_datetime.strftime("%I:%M:%S %p")}
                </div>
                <div style="
                    font-size: 22px;
                    opacity: 0.7;
                    margin-top: 10px;
                ">
                    {current_datetime.strftime("%A, %B %d, %Y")}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    display_live_clock()

    st.divider()

    # Aircraft activity
    clock_col1, clock_col2 = st.columns(2)

    with clock_col1:
        st.metric(
            "Aircraft Detected",
            len(aircraft_list)
        )

    with clock_col2:
        st.metric(
            "Recognized Callsigns",
            recognized_callsigns
        )

    st.divider()

    # Mini live aircraft radar
    st.subheader("✈️ Aircraft Radar")

    
    # Interactive mini radar
    clock_map_result = st_folium(
        radar_map,
        width=None,
        height=450,
        use_container_width=True,
        key="clock_mode_radar_map"
    )

    # Detect aircraft selected on the mini radar
    clock_selected_aircraft = None

    if clock_map_result and clock_map_result.get("last_object_clicked"):

        clicked = clock_map_result["last_object_clicked"]

        clicked_lat = clicked.get("lat")
        clicked_lon = clicked.get("lng")

        if clicked_lat is not None and clicked_lon is not None:

            closest_distance = float("inf")

            for plane in aircraft_list:

                distance = (
                    (plane["Latitude"] - clicked_lat) ** 2
                    + (plane["Longitude"] - clicked_lon) ** 2
                ) ** 0.5

                if distance < closest_distance:
                    closest_distance = distance
                    clock_selected_aircraft = plane

            if closest_distance > 0.002:
                clock_selected_aircraft = None

    # Display selected aircraft information
    if clock_selected_aircraft:

        st.divider()
        st.subheader("Selected Aircraft")

        st.write(
            f"**Flight:** {clock_selected_aircraft['Flight']}"
        )

        st.write(
            f"**Airline / Operator:** {clock_selected_aircraft['Airline']}"
        )

        st.write(
            f"**Aircraft Model:** {clock_selected_aircraft['Aircraft Model']}"
        )

        st.write(
            f"**Registration:** {clock_selected_aircraft['Registration']}"
        )

        st.write(
            f"**Altitude:** {clock_selected_aircraft['Altitude (ft)']} ft"
        )

        st.write(
            f"**Speed:** {clock_selected_aircraft['Speed (knots)']} knots"
        )


    st.caption(
        "Flight4Con | Live Aircraft Tracking"
    )

    # Stop here so Clock Mode doesn't display the full radar page
    st.stop()


# Display radar summary metrics
metric_one, metric_two, metric_three = st.columns(3)

with metric_one:
    st.metric(
        "Aircraft Detected",
        len(aircraft_list)
    )

with metric_two:
    st.metric(
        "Recognized Callsigns",
        recognized_callsigns
    )

with metric_three:
    st.metric(
        "Aircraft With Trails",
        aircraft_with_trails
    )



# ----------------------------------
# DISPLAY RADAR AND AIRCRAFT DETAILS
# ----------------------------------

st.subheader("Live Aircraft Radar")

# Two-column layout
map_column = st.container()

# Display interactive map
with map_column:

    map_result = st_folium(
        radar_map,
        width=None,
        height=750,
        use_container_width=True,
        key="flight_radar_map"
    )

# Detect which aircraft was clicked
clicked_aircraft = None

if map_result and map_result.get("last_object_clicked"):

    clicked = map_result["last_object_clicked"]

    clicked_lat = clicked.get("lat")
    clicked_lon = clicked.get("lng")

    if clicked_lat is not None and clicked_lon is not None:

        closest_distance = float("inf")

        for plane in aircraft_list:

            lat_difference = abs(
                plane["Latitude"] - clicked_lat
            )

            lon_difference = abs(
                plane["Longitude"] - clicked_lon
            )

            distance = (
                lat_difference ** 2 +
                lon_difference ** 2
            ) ** 0.5

            if distance < closest_distance:
                closest_distance = distance
                clicked_aircraft = plane

        # Only select a nearby aircraft marker
        if closest_distance > 0.002:
            clicked_aircraft = None

# Remember the selected aircraft for trail display
if clicked_aircraft:
    st.session_state.selected_aircraft_hex = (
        clicked_aircraft["ICAO Hex"]
    )

# Display selected aircraft information
info_column = st.container()

with info_column:

    st.subheader("Aircraft Information")

    if clicked_aircraft:

        st.markdown(
            f"### {clicked_aircraft['Flight']}"
        )

                
        # Aircraft identity information
        with st.container(border=True):

            st.success("Aircraft selected")

            identity_col1, identity_col2, identity_col3 = st.columns(3)

            with identity_col1:
                st.markdown("**AIRLINE / OPERATOR**")
                st.write(clicked_aircraft["Airline"])

                st.markdown("**AIRCRAFT MODEL**")
                st.write(clicked_aircraft["Aircraft Model"])

            with identity_col2:
                st.markdown("**ICAO HEX**")
                st.write(clicked_aircraft["ICAO Hex"])

                st.markdown("**AIRCRAFT TYPE**")
                st.write(clicked_aircraft["Aircraft"])

            with identity_col3:
                st.markdown("**SQUAWK**")
                st.write(clicked_aircraft["Squawk"])

                st.markdown("**REGISTRATION**")
                st.write(clicked_aircraft["Registration"])

            st.divider()

            st.markdown("### Flight Performance")

            performance_col1, performance_col2, performance_col3 = st.columns(3)

            with performance_col1:
                st.metric(
                    "Altitude",
                    f"{clicked_aircraft['Altitude (ft)']} ft"
                )

                st.markdown("**VERTICAL SPEED**")
                st.write(clicked_aircraft["Vertical Speed"])

            with performance_col2:
                st.metric(
                    "Ground Speed",
                    f"{clicked_aircraft['Speed (knots)']} knots"
                )

                st.metric(
                    "Heading",
                    f"{clicked_aircraft['Heading']}°"
                )

            with performance_col3:
                st.markdown("**CURRENT POSITION**")
                st.write(f"Latitude: {clicked_aircraft['Latitude']}")
                st.write(f"Longitude: {clicked_aircraft['Longitude']}")

            st.divider()

            st.markdown("### Flight Route")

            route_col1, route_col2 = st.columns(2)

            with route_col1:
                st.markdown("**DEPARTURE**")
                st.write("Not yet identified")

            with route_col2:
                st.markdown("**DESTINATION**")
                st.write("Not yet identified")

            st.caption(
                "Verified route information will be added when "
                "a suitable flight-information data source is available."
            )


    else:

        st.info(
            "Click an airplane on the map "
            "to view its flight information."
        )


# ----------------------------------
# AIRCRAFT TABLE
# ----------------------------------

st.subheader("All Detected Aircraft")

if aircraft_list:
   

    st.dataframe(
        aircraft_list,
        width="stretch",
        hide_index=True
    )

else:

    st.info(
        "No aircraft with available coordinates "
        "were detected in the selected range."
    )

st.caption(
    "Flight4Con | ADS-B aircraft tracking"
)
