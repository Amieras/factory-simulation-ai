import sys
from auth import require_staff_login
from pathlib import Path

import pandas as pd
import streamlit as st

# Allow the frontend to import the existing planner package.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.client import FactoryClient


st.set_page_config(
    page_title="Kenari Electronics | AI Production Planner",
    page_icon="🏭",
    layout="wide"
)

require_staff_login()

@st.cache_data(ttl=10)
def load_factory_data():
    """Retrieve current factory information from the simulator API."""
    client = FactoryClient()

    health = client.health()
    briefing = client.get_briefing()
    master = client.get_master()

    return health, briefing, master


# Sidebar
st.sidebar.title("🏭 Factory Planner")
st.sidebar.caption("AI Production Decision Support")

if st.sidebar.button("🔄 Refresh factory data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()
st.sidebar.info(
    "This dashboard displays factory information. "
    "It does not submit production or purchase plans."
)


# Main dashboard
st.title("Kenari Electronics")
st.subheader("Factory Operations Dashboard")

st.caption(
    "Live factory information retrieved from the factory simulator."
)

try:
    health, briefing, master = load_factory_data()

except Exception as error:
    st.error("Unable to connect to the factory simulator.")
    st.code(str(error))
    st.info(
        "Check that the simulator server is running "
        "at http://127.0.0.1:8090."
    )
    st.stop()


# Connection status
st.success("Factory simulator connected successfully.")

orders = briefing.get("orders", [])
inbox = briefing.get("inbox", [])
stock = briefing.get("stock", {})
station_status = briefing.get("station_status", {})
stations = master.get("stations", {})


# KPI cards
st.markdown("### Factory Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Current Day",
        briefing.get("day", "N/A")
    )

with col2:
    st.metric(
        "Open Orders",
        len(orders)
    )

with col3:
    st.metric(
        "Incoming Messages",
        len(inbox)
    )

with col4:
    st.metric(
        "Materials Tracked",
        len(stock)
    )


st.divider()


# Machine status
st.markdown("### Machine Status")

machine_rows = []

for station, details in stations.items():
    machine_rows.append({
        "Station": station,
        "Status": station_status.get(station, "UNKNOWN"),
        "Daily Capacity (minutes)": details.get(
            "capacity_min_per_day", "N/A"
        )
    })

if machine_rows:
    st.dataframe(
        pd.DataFrame(machine_rows),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No station information available.")


st.divider()


# Production orders
st.markdown("### Production Orders")

order_rows = []

for order in orders:
    order_rows.append({
        "Order ID": order.get("id"),
        "Product": order.get("product"),
        "Quantity": order.get("qty"),
        "Due Day": order.get("due"),
        "Rush Order": order.get("rush", False),
        "WIP": str(order.get("wip", {}))
    })

if order_rows:
    st.dataframe(
        pd.DataFrame(order_rows),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No open production orders.")


st.divider()


# Material stock
st.markdown("### Material Inventory")

stock_rows = [
    {
        "Material": material,
        "Available Stock": quantity
    }
    for material, quantity in stock.items()
]

if stock_rows:
    st.dataframe(
        pd.DataFrame(stock_rows),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No material stock information available.")


st.divider()

st.caption(
    "AI Production Planning and Decision Support System | "
    "Streamlit Frontend | Dry-run safety mode"
)
