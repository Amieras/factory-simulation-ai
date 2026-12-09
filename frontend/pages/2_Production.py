import sys
from auth import require_staff_login
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.client import FactoryClient
from planner.production import build_production_plan


st.set_page_config(
    page_title="Production Planning",
    page_icon="🏭",
    layout="wide"
)

require_staff_login()

st.title("Production Planning")
st.caption("Production scheduling and dry-run validation")


@st.cache_data(ttl=10)
def load_data():
    client = FactoryClient()
    briefing = client.get_briefing()
    master = client.get_master()
    return briefing, master


try:
    briefing, master = load_data()
except Exception as error:
    st.error("Could not retrieve factory data.")
    st.code(str(error))
    st.stop()


# Current factory information
orders = briefing.get("orders", [])

col1, col2, col3 = st.columns(3)

col1.metric("Factory Day", briefing.get("day", "N/A"))
col2.metric("Open Orders", len(orders))
col3.metric("Production Stations", len(master.get("stations", {})))


st.divider()
st.subheader("Open Production Orders")

order_rows = []

for order in orders:
    order_rows.append({
        "Order ID": order.get("id"),
        "Product": order.get("product"),
        "Quantity": order.get("qty"),
        "Due Day": order.get("due"),
        "Rush": order.get("rush", False),
        "Penalty per Day": order.get("penalty_per_day", 0)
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
st.subheader("Generate Production Plan")

st.write(
    "Generate a proposed production schedule using the existing "
    "production planning algorithm."
)

if st.button("Generate Production Plan", type="primary"):
    try:
        plan = build_production_plan(briefing, master)
        st.session_state["production_plan"] = plan
        st.session_state.pop("production_dry_run", None)
        st.success("Production plan generated.")
    except Exception as error:
        st.error("Production planning failed.")
        st.exception(error)


# Display proposed plan
plan = st.session_state.get("production_plan")

if plan:
    runs = plan.get("runs", [])

    st.subheader("Proposed Production Runs")

    st.metric("Total Proposed Runs", len(runs))

    if runs:
        run_df = pd.DataFrame(runs)

        st.dataframe(
            run_df,
            use_container_width=True,
            hide_index=True
        )

        station_summary = (
            run_df.groupby("station")["qty"]
            .sum()
            .reset_index()
            .rename(columns={
                "station": "Station",
                "qty": "Total Planned Units"
            })
        )

        st.subheader("Planned Quantity by Station")

        st.bar_chart(
            station_summary.set_index("Station")
        )

        st.dataframe(
            station_summary,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("The planner did not generate any production runs.")

    st.divider()
    st.subheader("Dry-run Validation")

    st.warning(
        "This validates the proposed plan only. "
        "It does not submit production."
    )

    if st.button("Validate Production Plan"):
        try:
            client = FactoryClient()
            result = client.dry_run(plan)

            st.session_state["production_dry_run"] = result

            st.success("Dry-run validation completed.")
        except Exception as error:
            st.error("Dry-run validation failed.")
            st.exception(error)

    dry_run_result = st.session_state.get("production_dry_run")

    if dry_run_result is not None:
        st.subheader("Validation Result")
        st.json(dry_run_result)

        st.caption(
            "The result above is from simulator dry-run validation."
        )

        st.success("No production submission was performed.")

else:
    st.info("Click Generate Production Plan to begin.")

st.divider()

st.caption(
    "Production planning interface | "
    "Proposed plans only | Dry-run safety mode"
)
