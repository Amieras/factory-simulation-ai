
import sys
from pathlib import Path
from auth import require_staff_login

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.client import FactoryClient

st.set_page_config(
    page_title="Machine Monitoring",
    page_icon="⚙️",
    layout="wide"
)
require_staff_login()

st.title("Machine Monitoring")
st.caption("Monitor factory station status and rated daily capacity.")


# --------------------------------------------------
# LOAD FACTORY DATA
# --------------------------------------------------

@st.cache_data(ttl=10)
def load_factory_data():
    client = FactoryClient()
    briefing = client.get_briefing()
    master = client.get_master()
    return briefing, master


if st.sidebar.button("Refresh machine data"):
    st.cache_data.clear()
    st.rerun()

try:
    briefing, master = load_factory_data()

except Exception as error:
    st.error("Unable to retrieve machine information.")
    st.exception(error)
    st.stop()


# --------------------------------------------------
# EXTRACT STATION INFORMATION
# --------------------------------------------------

stations = master.get("stations", {})
station_status = briefing.get("station_status", {})

machine_rows = []

for station_id, details in stations.items():

    status = station_status.get(station_id, "UNKNOWN")

    capacity = details.get(
        "capacity_min_per_day",
        None
    )

    machine_rows.append({
        "Station": station_id,
        "Status": status,
        "Daily Capacity (minutes)": capacity
    })


if not machine_rows:
    st.warning("No station information is available.")
    st.stop()

machine_df = pd.DataFrame(machine_rows)


# --------------------------------------------------
# OVERVIEW METRICS
# --------------------------------------------------

st.subheader("Machine Overview")

total_stations = len(machine_rows)

available_stations = sum(
    1 for row in machine_rows
    if str(row["Status"]).upper() in ["AVAILABLE", "ACTIVE", "RUNNING", "OPERATIONAL"]
)

unavailable_stations = sum(
    1 for row in machine_rows
    if str(row["Status"]).upper() in ["DOWN", "OFFLINE", "MAINTENANCE", "STOPPED"]
)

unknown_stations = total_stations - available_stations - unavailable_stations

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Stations", total_stations)
col2.metric("Available / Active", available_stations)
col3.metric("Unavailable", unavailable_stations)
col4.metric("Unknown Status", unknown_stations)

st.divider()


# --------------------------------------------------
# STATION STATUS TABLE
# --------------------------------------------------

st.subheader("Station Status")

st.dataframe(
    machine_df,
    use_container_width=True,
    hide_index=True
)

st.divider()


# --------------------------------------------------
# DAILY CAPACITY
# --------------------------------------------------

st.subheader("Rated Daily Machine Capacity")

capacity_df = machine_df[
    ["Station", "Daily Capacity (minutes)"]
].copy()

capacity_df["Daily Capacity (minutes)"] = pd.to_numeric(
    capacity_df["Daily Capacity (minutes)"],
    errors="coerce"
)

capacity_df = capacity_df.dropna(
    subset=["Daily Capacity (minutes)"]
)

if not capacity_df.empty:

    st.bar_chart(
        capacity_df.set_index("Station")
    )

    total_capacity = capacity_df[
        "Daily Capacity (minutes)"
    ].sum()

    st.metric(
        "Total Rated Daily Capacity",
        f"{total_capacity:,.1f} minutes"
    )

else:
    st.info("Daily capacity information is unavailable.")

st.divider()


# --------------------------------------------------
# MACHINE STATUS DETAILS
# --------------------------------------------------

st.subheader("Station Details")

selected_station = st.selectbox(
    "Select a station",
    list(stations.keys())
)

if selected_station:

    details = stations[selected_station]

    st.markdown(f"#### {selected_station}")

    st.write("**Current status:**",
             station_status.get(selected_station, "UNKNOWN"))

    st.json(details)


# --------------------------------------------------
# IMPORTANT NOTE
# --------------------------------------------------

st.divider()

st.info(
    "This page displays station status and rated daily capacity "
    "from the factory simulator. It does not provide live sensor "
    "telemetry, vibration readings, temperature readings, or "
    "predictive maintenance unless those data sources are added."
)

st.caption(
    "AI Production Decision Support System | Machine Monitoring"
)
