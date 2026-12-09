
import sys
from pathlib import Path
from auth import require_staff_login

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from planner.client import FactoryClient
from planner.message_parser import parse_inbox

st.set_page_config(
    page_title="Events & Alerts",
    page_icon="🚨",
    layout="wide"
)

require_staff_login()

st.title("Events & Alerts")
st.caption(
    "Review incoming factory messages, identify possible events, "
    "and highlight messages requiring human attention."
)


# --------------------------------------------------
# LOAD FACTORY DATA
# --------------------------------------------------

@st.cache_data(ttl=10)
def load_factory_data():
    client = FactoryClient()
    briefing = client.get_briefing()
    return briefing


if st.sidebar.button("Refresh messages"):
    st.cache_data.clear()
    st.rerun()

try:
    briefing = load_factory_data()
except Exception as error:
    st.error("Unable to retrieve factory messages.")
    st.exception(error)
    st.stop()


inbox = briefing.get("inbox", [])

st.metric("Incoming Messages", len(inbox))

st.divider()


# --------------------------------------------------
# DISPLAY ORIGINAL INBOX
# --------------------------------------------------

st.subheader("Incoming Factory Messages")

if inbox:
    inbox_df = pd.DataFrame(inbox)

    st.dataframe(
        inbox_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("There are currently no incoming factory messages.")

st.divider()


# --------------------------------------------------
# PARSE AND CLASSIFY MESSAGES
# --------------------------------------------------

st.subheader("AI Message Classification")

if st.button("Analyse Incoming Messages", type="primary"):

    try:
        parsed_messages = parse_inbox(inbox)

        st.session_state["parsed_factory_messages"] = parsed_messages

    except Exception as error:
        st.error("Message analysis failed.")
        st.exception(error)


# --------------------------------------------------
# DISPLAY CLASSIFICATION RESULTS
# --------------------------------------------------

parsed_messages = st.session_state.get(
    "parsed_factory_messages"
)


def contains_review_flag(value):
    """Find true human-review flags in nested parser output."""

    if isinstance(value, dict):
        for key, item in value.items():
            if "review" in str(key).lower() and item is True:
                return True

            if contains_review_flag(item):
                return True

    elif isinstance(value, list):
        return any(contains_review_flag(item) for item in value)

    return False


if parsed_messages is not None:

    st.markdown("#### Classification Results")

    if isinstance(parsed_messages, list) and parsed_messages:

        parsed_df = pd.DataFrame(parsed_messages)

        st.dataframe(
            parsed_df,
            use_container_width=True,
            hide_index=True
        )

        review_messages = [
            message
            for message in parsed_messages
            if contains_review_flag(message)
        ]

        col1, col2 = st.columns(2)

        col1.metric(
            "Messages Analysed",
            len(parsed_messages)
        )

        col2.metric(
            "Messages Requiring Review",
            len(review_messages)
        )

        if review_messages:
            st.warning(
                "Human review is required for one or more messages."
            )

            st.markdown("#### Messages Requiring Human Review")

            st.dataframe(
                pd.DataFrame(review_messages),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success(
                "No explicit human-review flags were found "
                "in the parser output."
            )

    elif isinstance(parsed_messages, list):
        st.info("The parser returned no classified messages.")

    else:
        st.json(parsed_messages)

else:
    st.info(
        "Click 'Analyse Incoming Messages' to classify "
        "the messages from the factory inbox."
    )


# --------------------------------------------------
# SAFETY AND SCOPE
# --------------------------------------------------

st.divider()

st.subheader("Review and Safety")

st.warning(
    "Message classification is decision support only. "
    "A detected event does not automatically change production "
    "schedules, purchase orders, or supplier selections."
)

st.info(
    "Messages requiring human review should be checked by an "
    "authorised person before operational decisions are made."
)

st.caption(
    "AI Production Decision Support System | "
    "Event classification | Human review required"
)
