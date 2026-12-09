
import sys
from pathlib import Path
from auth import require_staff_login

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.client import FactoryClient
from planner.materials import build_purchase_recommendations
from planner.engine import consolidate_purchases


st.set_page_config(
    page_title="Materials & Procurement",
    page_icon="📦",
    layout="wide"
)

require_staff_login()

st.title("Materials & Procurement")
st.caption("Material requirements, supplier recommendations and purchase-plan validation.")

# --------------------------------------------------
# LOAD FACTORY DATA
# --------------------------------------------------

@st.cache_data(ttl=10)
def load_factory_data():
    client = FactoryClient()
    briefing = client.get_briefing()
    master = client.get_master()
    return briefing, master


try:
    briefing, master = load_factory_data()
except Exception as error:
    st.error("Could not retrieve factory data.")
    st.code(str(error))
    st.info("Check that the factory simulator is running at http://127.0.0.1:8090.")
    st.stop()


# --------------------------------------------------
# FACTORY OVERVIEW
# --------------------------------------------------

orders = briefing.get("orders", [])
stock = briefing.get("stock", {})

col1, col2, col3 = st.columns(3)

col1.metric("Factory Day", briefing.get("day", "N/A"))
col2.metric("Open Orders", len(orders))
col3.metric("Materials in Inventory", len(stock))

st.divider()


# --------------------------------------------------
# CURRENT INVENTORY
# --------------------------------------------------

st.subheader("Current Material Inventory")

inventory_rows = [
    {
        "Material": material,
        "Available Stock": quantity
    }
    for material, quantity in stock.items()
]

if inventory_rows:
    st.dataframe(
        pd.DataFrame(inventory_rows),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No inventory information available.")

st.divider()


# --------------------------------------------------
# GENERATE PROCUREMENT RECOMMENDATIONS
# --------------------------------------------------

st.subheader("Procurement Recommendations")

st.write(
    "Generate recommendations using the existing procurement planning logic."
)

if st.button("Generate Purchase Recommendations", type="primary"):

    try:
        recommendations = build_purchase_recommendations(
            briefing,
            master
        )

        purchase_lines = consolidate_purchases(recommendations)

        st.session_state["material_recommendations"] = recommendations
        st.session_state["consolidated_purchase_lines"] = purchase_lines
        st.session_state.pop("purchase_dry_run_result", None)

        st.success("Purchase recommendations generated.")

    except Exception as error:
        st.error("Unable to generate procurement recommendations.")
        st.exception(error)


# --------------------------------------------------
# DISPLAY RECOMMENDATIONS
# --------------------------------------------------

recommendations = st.session_state.get(
    "material_recommendations"
)

purchase_lines = st.session_state.get(
    "consolidated_purchase_lines"
)

if recommendations is not None:

    recommendation_df = pd.DataFrame(recommendations)

    st.markdown("#### Individual Material Recommendations")

    if not recommendation_df.empty:
        st.metric(
            "Total Recommendations",
            len(recommendation_df)
        )

        st.dataframe(
            recommendation_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No material recommendations were generated.")

    st.markdown("#### Consolidated Purchase Lines")

    purchase_df = pd.DataFrame(purchase_lines)

    if not purchase_df.empty:
        st.metric(
            "Consolidated Purchase Lines",
            len(purchase_df)
        )

        st.dataframe(
            purchase_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No purchase lines require consolidation.")

    st.divider()


    # --------------------------------------------------
    # PROCUREMENT ALERTS
    # --------------------------------------------------

    st.subheader("Procurement Alerts")

    alert_statuses = {
        "No supplier available",
        "Cannot arrive by due date"
    }

    if "status" in recommendation_df.columns:

        alerts = recommendation_df[
            recommendation_df["status"].isin(alert_statuses)
        ]

        if not alerts.empty:
            st.warning(
                f"{len(alerts)} procurement recommendation(s) need review."
            )

            st.dataframe(
                alerts,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("No critical procurement alerts detected.")

    else:
        st.info(
            "The recommendation data does not contain a status column."
        )

    st.divider()


    # --------------------------------------------------
    # PURCHASE PLAN DRY-RUN
    # --------------------------------------------------

    st.subheader("Purchase Plan Validation")

    st.warning(
        "This validation uses dry-run mode only. "
        "It does not submit or commit any purchases."
    )

    if st.button("Validate Purchase Plan (Dry-run)"):

        try:
            client = FactoryClient()

            purchase_plan = {
                "day": briefing.get("day"),
                "runs": [],
                "purchases": purchase_lines,
                "overtime": {}
            }

            result = client.dry_run(purchase_plan)

            st.session_state["purchase_dry_run_result"] = result

        except Exception as error:
            st.error("Purchase plan dry-run failed.")
            st.exception(error)


    # --------------------------------------------------
    # DISPLAY DRY-RUN RESULT
    # --------------------------------------------------

    dry_run_result = st.session_state.get(
        "purchase_dry_run_result"
    )

    if dry_run_result is not None:

        st.markdown("#### Dry-run Result")

        st.json(dry_run_result)

        st.success(
            "Dry-run request completed. "
            "No purchase plan was submitted."
        )

else:
    st.info(
        "Click 'Generate Purchase Recommendations' to begin."
    )


# --------------------------------------------------
# SAFETY INFORMATION
# --------------------------------------------------

st.divider()

st.caption(
    "AI Production Decision Support System | "
    "Procurement recommendations | Dry-run safety mode"
)
