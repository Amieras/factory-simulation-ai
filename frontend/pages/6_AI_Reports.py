
import sys
import json
from pathlib import Path
from auth import require_staff_login

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.engine import FactoryDecisionEngine

st.set_page_config(
    page_title="AI Decision-Support Reports",
    page_icon="📊",
    layout="wide"
)

require_staff_login()

st.title("AI Decision-Support Reports")
st.caption(
    "Consolidated factory decision-support results, "
    "production validation, procurement validation and review flags."
)


# --------------------------------------------------
# GENERATE REPORT
# --------------------------------------------------

st.subheader("Generate Factory Decision Report")

st.write(
    "Run the existing decision engine to retrieve factory data, "
    "generate production and procurement plans, and validate them "
    "using simulator dry-run requests."
)

st.warning(
    "Generating this report runs production and purchase dry-run "
    "validations. It does not submit production plans or purchases."
)

if st.button("Generate AI Decision-Support Report", type="primary"):

    try:
        with st.spinner("Running factory decision engine..."):
            engine = FactoryDecisionEngine()
            report = engine.run()

        st.session_state["factory_decision_report"] = report

        st.success("Decision-support report generated successfully.")

    except Exception as error:
        st.error("Unable to generate the decision-support report.")
        st.exception(error)


# --------------------------------------------------
# DISPLAY REPORT
# --------------------------------------------------

report = st.session_state.get("factory_decision_report")

if report is not None:

    st.divider()

    summary = report.get("summary", {})
    safety = report.get("safety", {})

    st.subheader("1. Factory Performance Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Factory Day",
        str(report.get("day", "N/A"))
    )

    col2.metric(
        "Open Orders",
        summary.get("open_orders", 0)
    )

    col3.metric(
        "Production Runs",
        summary.get("production_runs", 0)
    )

    col4.metric(
        "Purchase Recommendations",
        summary.get("purchase_recommendations", 0)
    )

    col5, col6, col7 = st.columns(3)

    col5.metric(
        "Consolidated Purchase Lines",
        summary.get("purchase_lines", 0)
    )

    col6.metric(
        "Messages Requiring Review",
        summary.get("messages_requiring_review", 0)
    )

    col7.metric(
        "Procurement Alerts",
        summary.get("procurement_alerts", 0)
    )

    st.divider()


    # --------------------------------------------------
    # HUMAN REVIEW
    # --------------------------------------------------

    st.subheader("2. Human Review Requirements")

    if summary.get("human_review_needed", False):
        st.warning(
            "Human review is required before operational decisions "
            "are considered."
        )
    else:
        st.success(
            "The engine did not identify any current human-review flags."
        )

    st.write(
        "**Message review needed:**",
        summary.get("message_review_needed", False)
    )

    st.write(
        "**Procurement review needed:**",
        summary.get("procurement_review_needed", False)
    )

    messages = report.get("messages_requiring_review", [])

    if messages:
        st.markdown("#### Messages Requiring Review")
        st.dataframe(
            pd.DataFrame(messages),
            use_container_width=True,
            hide_index=True
        )

    alerts = report.get("procurement_alerts", [])

    if alerts:
        st.markdown("#### Procurement Alerts")
        st.dataframe(
            pd.DataFrame(alerts),
            use_container_width=True,
            hide_index=True
        )

    st.divider()


    # --------------------------------------------------
    # PRODUCTION RESULTS
    # --------------------------------------------------

    st.subheader("3. Production Planning Results")

    production_plan = report.get("production_plan", {})

    if isinstance(production_plan, dict):
        production_runs = production_plan.get("runs", [])

        if production_runs:
            st.write(f"Proposed production runs: {len(production_runs)}")

            st.dataframe(
                pd.DataFrame(production_runs),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No production runs were returned.")
    else:
        st.json(production_plan)

    with st.expander("Production Dry-run Validation"):
        st.json(report.get("production_dry_run", {}))

    st.divider()


    # --------------------------------------------------
    # PROCUREMENT RESULTS
    # --------------------------------------------------

    st.subheader("4. Procurement Planning Results")

    recommendations = report.get(
        "materials_recommendations", []
    )

    if recommendations:
        st.write(
            f"Individual recommendations: {len(recommendations)}"
        )

        st.dataframe(
            pd.DataFrame(recommendations),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No material recommendations were returned.")

    purchase_plan = report.get("purchase_plan", {})

    if isinstance(purchase_plan, dict):
        purchases = purchase_plan.get("purchases", [])

        st.markdown("#### Consolidated Purchase Plan")

        if purchases:
            st.dataframe(
                pd.DataFrame(purchases),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No consolidated purchase lines were returned.")

    with st.expander("Purchase Dry-run Validation"):
        st.json(report.get("purchase_dry_run", {}))

    st.divider()


    # --------------------------------------------------
    # SAFETY STATUS
    # --------------------------------------------------

    st.subheader("5. System Safety Status")

    safety_checks = {
        "Dry-run only": safety.get("dry_run_only", False),
        "Production submitted": safety.get("production_submitted", False),
        "Purchases submitted": safety.get("purchases_submitted", False),
        "Automatic execution allowed": safety.get(
            "automatic_execution_allowed", False
        )
    }

    safety_df = pd.DataFrame([
        {
            "Safety Control": name,
            "Current Value": value
        }
        for name, value in safety_checks.items()
    ])

    st.dataframe(
        safety_df,
        use_container_width=True,
        hide_index=True
    )

    if (
        safety.get("dry_run_only") is True
        and safety.get("production_submitted") is False
        and safety.get("purchases_submitted") is False
        and safety.get("automatic_execution_allowed") is False
    ):
        st.success("All expected dry-run safety flags are intact.")
    else:
        st.error(
            "Unexpected safety flag values. Review the report "
            "before proceeding."
        )

    st.divider()


    # --------------------------------------------------
    # COMPLETE JSON REPORT
    # --------------------------------------------------

    st.subheader("6. Complete Decision-Support Report")

    with st.expander("View complete report JSON"):
        st.json(report)

    report_json = json.dumps(
        report,
        indent=4,
        default=str
    )

    st.download_button(
        label="Download Decision Report (JSON)",
        data=report_json,
        file_name="factory_decision_report.json",
        mime="application/json"
    )

else:
    st.info(
        "Click 'Generate AI Decision-Support Report' "
        "to generate the consolidated report."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI Production Decision Support System | "
    "Decision-support reporting | Dry-run safety mode"
)
